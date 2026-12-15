"""Refresh a complete, dated NBA roster snapshot without changing simulated moves."""
import argparse
import json
import logging
import time
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.dialects.mysql import insert

from app.config import settings
from app.db import engine
from app.models import Division, Player, PlayerStatistics, RosterMembership, Season, Team

LOG = logging.getLogger(__name__)
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def upsert(connection, model, values, fields):
    statement = insert(model.__table__).values(**values)
    connection.execute(statement.on_duplicate_key_update(
        **{field: statement.inserted[field] for field in fields}
    ))


def fetch(make_endpoint, key, filename, use_cache):
    path = RAW / filename
    if use_cache and path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))

    for attempt in range(4):
        try:
            result = make_endpoint().get_normalized_dict()[key]
            if not result:
                raise ValueError(f"Empty dataset {key}")
            break
        except Exception as exc:
            retry_after = getattr(getattr(exc, "response", None), "headers", {}).get("Retry-After", "")
            wait = min(60, int(retry_after)) if retry_after.isdigit() else 2 ** (attempt + 1)
            if attempt == 3:
                LOG.error("NBA dataset %s failed after four requests: %s", filename, type(exc).__name__)
                raise
            LOG.warning("Retrying NBA dataset %s in %ss", filename, wait)
            time.sleep(wait)

    RAW.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(result), encoding="utf-8")
    temporary.replace(path)
    time.sleep(0.8)
    return result


def number(value):
    return int(value) if str(value).isdigit() else None


def inches(value):
    parts = str(value).split("-")
    return int(parts[0]) * 12 + int(parts[1]) if len(parts) == 2 and all(p.isdigit() for p in parts) else None


def birth_date(value):
    for pattern in ("%Y-%m-%d", "%b %d, %Y"):
        try:
            return datetime.strptime(str(value).split("T")[0], pattern).date()
        except ValueError:
            continue
    return None


def snapshot(season, observed, use_cache, enrich, stats):
    from nba_api.stats.endpoints import commonplayerinfo, commonteamroster, leaguedashplayerstats, leaguestandingsv3
    from nba_api.stats.static.teams import get_teams

    def get(make_endpoint, key, name):
        return fetch(make_endpoint, key, f"{season}-{observed}-{name}.json", use_cache)

    standings = get(lambda: leaguestandingsv3.LeagueStandingsV3(season=season, timeout=30), "Standings", "standings")
    geography = {int(row["TeamID"]): (row["Conference"], row["Division"]) for row in standings}
    teams, players, assignments = [], {}, {}
    franchises = get_teams()
    if len(franchises) != 30 or {int(t["id"]) for t in franchises} != set(geography):
        raise ValueError("Expected standings for the same 30 NBA franchises as nba_api")
    for franchise in franchises:
        team_id = int(franchise["id"])
        conference, division = geography[team_id]
        teams.append({"id": team_id, "name": franchise["full_name"], "city": franchise["city"],
                      "abbreviation": franchise["abbreviation"], "conference": conference, "division": division})
        roster = get(lambda: commonteamroster.CommonTeamRoster(team_id=team_id, season=season, timeout=30),
                     "CommonTeamRoster", f"roster-{team_id}")
        for row in roster:
            player_id = int(row["PLAYER_ID"])
            if player_id in assignments:
                raise ValueError(f"Player {player_id} appears more than once in this league snapshot")
            players[player_id] = {
                "id": player_id, "name": row["PLAYER"], "position": row["POSITION"] or None,
                "height_inches": inches(row.get("HEIGHT")), "weight_lbs": number(row.get("WEIGHT")),
                "birth_date": birth_date(row.get("BIRTH_DATE")),
            }
            jersey = row.get("NUM")
            assignments[player_id] = (team_id, str(jersey) if jersey not in ("", None) else None)
    if enrich:
        for player_id, player in players.items():
            info = get(lambda: commonplayerinfo.CommonPlayerInfo(player_id=player_id, timeout=30),
                       "CommonPlayerInfo", f"player-{player_id}")[0]
            if int(info["PERSON_ID"]) != player_id:
                raise ValueError("Player info ID does not match roster ID")
            player.update(country=info.get("COUNTRY") or None,
                          draft_year=number(info.get("DRAFT_YEAR")),
                          draft_round=number(info.get("DRAFT_ROUND")),
                          draft_number=number(info.get("DRAFT_NUMBER")))
    totals = get(lambda: leaguedashplayerstats.LeagueDashPlayerStats(
        season=season, per_mode_detailed="Totals", timeout=30), "LeagueDashPlayerStats", "totals") if stats else []
    return teams, players, assignments, totals


def save_snapshot(season, observed, teams, players, assignments, totals, source_engine=None):
    year = int(season[:4])
    with (source_engine or engine()).begin() as connection:
        upsert(connection, Season, {"id": year, "label": season}, ("label",))
        latest = connection.execute(text("SELECT roster_observed_on FROM seasons WHERE id=:season FOR UPDATE"),
                                    {"season": year}).scalar_one()
        if latest and observed < latest:
            raise ValueError(f"Snapshot is older than the latest membership change ({latest})")
        for team in teams:
            values = {key: value for key, value in team.items() if key != "conference"}
            if team.get("division") and team.get("conference"):
                upsert(connection, Division, {"name": team["division"], "conference": team["conference"]},
                       ("conference",))
            upsert(connection, Team, values, tuple(key for key in values if key != "id"))
        for player in players.values():
            upsert(connection, Player, player, tuple(key for key, value in player.items() if key != "id" and value is not None))
        active = {row.player_id: row for row in connection.execute(text(
            "SELECT id, player_id, team_id, jersey FROM roster_memberships WHERE season_id=:season AND left_on IS NULL"
        ), {"season": year})}
        for player_id, record in active.items():
            if player_id not in assignments or assignments[player_id][0] != record.team_id:
                connection.execute(text("UPDATE roster_memberships SET left_on=:day WHERE id=:id"),
                                   {"day": observed, "id": record.id})
        for player_id, (team_id, jersey) in assignments.items():
            existing = active.get(player_id)
            if existing and existing.team_id == team_id:
                if jersey != existing.jersey:
                    connection.execute(text("UPDATE roster_memberships SET jersey=:jersey WHERE id=:id"),
                                       {"jersey": jersey, "id": existing.id})
                continue
            connection.execute(insert(RosterMembership.__table__).values(
                player_id=player_id, team_id=team_id, season_id=year, joined_on=observed, jersey=jersey
            ))
        connection.execute(text("UPDATE seasons SET roster_observed_on=:day WHERE id=:season"),
                           {"day": observed, "season": year})
        stat_ids = set()
        for row in totals:
            player_id = int(row["PLAYER_ID"])
            if player_id in stat_ids:
                raise ValueError(f"Multiple season totals for player {player_id}")
            stat_ids.add(player_id)
            if player_id not in players:
                upsert(connection, Player, {"id": player_id, "name": row["PLAYER_NAME"]}, ("name",))
            upsert(connection, PlayerStatistics,
                   {"player_id": player_id, "season_id": year, "games": int(row["GP"]),
                    "points": int(row["PTS"]), "rebounds": int(row["REB"]), "assists": int(row["AST"])},
                   ("games", "points", "rebounds", "assists"))


def run(season, observed, use_cache=False, enrich=False, stats=False):
    year = int(season[:4])
    if season != f"{year}-{(year + 1) % 100:02d}":
        raise ValueError("Use a season such as 2026-27")
    teams, players, assignments, totals = snapshot(season, observed, use_cache, enrich, stats)
    save_snapshot(season, observed, teams, players, assignments, totals)
    LOG.info("Imported %s teams, %s roster players and %s statistic rows", len(teams), len(players), len(totals))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--season", default=settings().nba_season)
    parser.add_argument("--snapshot-date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--use-cache", action="store_true")
    parser.add_argument("--enrich-players", action="store_true")
    parser.add_argument("--stats", action="store_true")
    args = parser.parse_args()
    run(args.season, args.snapshot_date, args.use_cache, args.enrich_players, args.stats)
