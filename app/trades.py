"""Preview and apply classroom trades in the simulation overlay."""
from collections import defaultdict
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import db
from app.queries import one, player_media, rows, run, team_media
from app.schemas import LegacyExecution, TradeDetail, TradeIn, TradePreview

router = APIRouter(tags=["Trades"], prefix="/trades")
DB = Annotated[Session, Depends(db)]
ZERO = Decimal(0)


def calc_preview(s, trade, lock=False):
    season = one(s, "SELECT * FROM seasons WHERE id=:id" + (" FOR UPDATE" if lock else ""), id=trade.season_id)
    if lock:
        for move in sorted(trade.picks, key=lambda item: item.asset_id):
            one(s, "SELECT id FROM draft_picks WHERE id=:id FOR UPDATE", id=move.asset_id)
    ids = sorted({team for move in trade.players + trade.picks for team in (move.from_team_id, move.to_team_id)})
    teams = {team_id: team_media(one(s, "SELECT * FROM team_profiles WHERE id=:id", id=team_id)) for team_id in ids}
    violations, warnings, player_details, missing = [], [], [], []
    incoming, outgoing = defaultdict(Decimal), defaultdict(Decimal)
    roster_delta, missing_delta = defaultdict(int), defaultdict(int)
    ownership_valid = True
    for move in sorted(trade.players, key=lambda item: item.asset_id):
        player = player_media(one(s, "SELECT id,name FROM players WHERE id=:id", id=move.asset_id))
        current = rows(s, "SELECT team_id,salary FROM roster_salaries WHERE season_id=:season AND player_id=:id",
                       season=trade.season_id, id=move.asset_id)
        if not current or current[0]["team_id"] != move.from_team_id:
            ownership_valid = False
            violations.append(f"Player {move.asset_id} is no longer on team {move.from_team_id}.")
        salary = current[0]["salary"] if current else None
        player_details.append({**move.model_dump(), "name": player["name"],
                               "headshot_url": player["headshot_url"], "salary": str(salary) if salary is not None else None})
        roster_delta[move.from_team_id] -= 1
        roster_delta[move.to_team_id] += 1
        if salary is None:
            missing.append(move.asset_id)
            missing_delta[move.from_team_id] -= 1
            missing_delta[move.to_team_id] += 1
        else:
            incoming[move.to_team_id] += salary
            outgoing[move.from_team_id] += salary
    for move in sorted(trade.picks, key=lambda item: item.asset_id):
        if lock:
            one(s, "SELECT id FROM draft_picks WHERE id=:id FOR UPDATE", id=move.asset_id)
        pick = one(s, "SELECT * FROM draft_asset_ownership WHERE id=:id", id=move.asset_id)
        if pick["current_team_id"] != move.from_team_id:
            ownership_valid = False
            violations.append(f"Pick {move.asset_id} is no longer owned by team {move.from_team_id}.")
        if pick["draft_year"] <= trade.season_id:
            violations.append(f"Pick {move.asset_id} is outside the future draft window for this season.")

    if missing:
        (violations if settings().trade_require_salaries else warnings).append("One or more moved salaries are unavailable.")

    projections, salary_delta = [], {}
    cap = season["salary_cap"]
    for team_id in ids:
        before = one(s, "SELECT * FROM team_cap_position WHERE season_id=:season AND team_id=:team",
                     season=trade.season_id, team=team_id)
        delta = incoming[team_id] - outgoing[team_id]
        salary_delta[team_id] = delta
        size = before["roster_size"]
        after_size = size + roster_delta[team_id]
        current_missing = size - before["known_salaries"]
        after_missing = current_missing + missing_delta[team_id]
        current = before["known_payroll"] if size and not current_missing else None
        projected = ((before["known_payroll"] or ZERO) + delta
                     if ownership_valid and after_size > 0 and after_missing == 0 else None)
        if ownership_valid and not 0 <= after_size <= settings().trade_max_roster:
            violations.append(f"Team {team_id} would have {after_size} roster players.")
        if any(m.from_team_id == team_id or m.to_team_id == team_id for m in trade.players) and ownership_valid:
            if current is None or projected is None or cap is None:
                (violations if settings().trade_require_salaries else warnings).append(
                    f"Salary matching could not be evaluated for team {team_id}."
                )
            elif projected > cap and delta > 0 and incoming[team_id] > (
                outgoing[team_id] * settings().trade_max_salary_ratio + settings().trade_salary_buffer
            ):
                violations.append(f"Team {team_id} exceeds the configured over-cap salary matching limit.")
        projections.append(dict(team=teams[team_id], current_roster=size, projected_roster=after_size,
                                incoming_known_salary=incoming[team_id], outgoing_known_salary=outgoing[team_id],
                                current_payroll=current, projected_payroll=projected,
                                current_cap_space=cap - current if cap is not None and current is not None else None,
                                projected_cap_space=cap - projected if cap is not None and projected is not None else None))
    return dict(valid=not violations, ownership_valid=ownership_valid, salary_data_complete=not missing,
                missing_salary_player_ids=sorted(missing), known_salary_delta=salary_delta,
                teams=projections, players=player_details, picks=trade.picks, violations=violations,
                warnings=warnings, note="Classroom simulation. Uses simplified trade rules.")


def trade_row(s, tid, lock=False):
    return one(s, "SELECT * FROM trades WHERE id=:id" + (" FOR UPDATE" if lock else ""), id=tid)


def assets(s, tid, lock=False):
    suffix = " FOR UPDATE" if lock else ""
    players = rows(s, "SELECT player_id AS asset_id,from_team_id,to_team_id FROM trade_players "
                   "WHERE trade_id=:id ORDER BY player_id" + suffix, id=tid)
    picks = rows(s, "SELECT pick_id AS asset_id,from_team_id,to_team_id FROM trade_picks "
                "WHERE trade_id=:id ORDER BY pick_id" + suffix, id=tid)
    return players, picks


def trade_media(s, trade):
    tid = trade['id']
    teams = rows(s, "SELECT t.* FROM trade_teams x JOIN team_profiles t ON t.id=x.team_id "
                 "WHERE x.trade_id=:id ORDER BY t.id", id=tid)
    players, picks = assets(s, tid)
    player_details = []
    for move in players:
        player = player_media(one(s, "SELECT id,name FROM players WHERE id=:id", id=move["asset_id"]))
        player_details.append({**move, "name": player["name"], "headshot_url": player["headshot_url"]})
    return {**trade, "teams": list(map(team_media, teams)), "players": player_details, "picks": picks}


def save_proposal(s, trade, team_ids):
    trade_id = run(s, "INSERT INTO trades(season_id) VALUES(:season)", season=trade.season_id).lastrowid
    for team_id in team_ids:
        run(s, "INSERT INTO trade_teams(trade_id,team_id) VALUES(:id,:team)", id=trade_id, team=team_id)
    for move in trade.players:
        run(s, "INSERT INTO trade_players(trade_id,player_id,from_team_id,to_team_id) VALUES(:id,:asset_id,:from_team_id,:to_team_id)",
            id=trade_id, **move.model_dump())
    for move in trade.picks:
        run(s, "INSERT INTO trade_picks(trade_id,pick_id,from_team_id,to_team_id) VALUES(:id,:asset_id,:from_team_id,:to_team_id)",
            id=trade_id, **move.model_dump())
    return trade_id


def require_valid(preview):
    if not preview["valid"]:
        raise HTTPException(status_code=409, detail=" ".join(preview["violations"]))


def move_assets(s, trade, tid):
    for move in trade.players:
        run(s, "INSERT INTO simulated_roster(player_id,season_id,team_id,trade_id) "
            "VALUES(:aid,:season,:team,:tid) ON DUPLICATE KEY UPDATE team_id=:team,trade_id=:tid",
            aid=move.asset_id, season=trade.season_id, team=move.to_team_id, tid=tid)
    for move in trade.picks:
        run(s, "INSERT INTO simulated_picks(pick_id,team_id,trade_id) VALUES(:aid,:team,:tid) "
            "ON DUPLICATE KEY UPDATE team_id=:team,trade_id=:tid",
            aid=move.asset_id, team=move.to_team_id, tid=tid)
    run(s, "UPDATE trades SET status='completed',executed_at=CURRENT_TIMESTAMP WHERE id=:tid", tid=tid)


def database_conflict(exc):
    if isinstance(exc, IntegrityError) or getattr(exc.orig, "args", (None,))[0] in {1205, 1213}:
        return HTTPException(409, "Trade conflicted with another update. Refresh asset ownership and retry.")
    return exc


@router.get("", response_model=list[TradeDetail])
def trades(s: DB, season: int | None = None, status: Literal["proposed", "completed", "cancelled"] | None = None,
           limit: Annotated[int, Query(ge=1, le=200)] = 50, offset: Annotated[int, Query(ge=0)] = 0):
    result = rows(s, "SELECT * FROM trades WHERE (:season IS NULL OR season_id=:season) "
                "AND (:status IS NULL OR status=:status) ORDER BY id DESC LIMIT :limit OFFSET :offset",
                season=season, status=status, limit=limit, offset=offset)
    return [trade_media(s, trade) for trade in result]


@router.post("/preview", response_model=TradePreview)
@router.post("/validate", response_model=TradePreview)
def preview(trade: TradeIn, s: DB):
    return calc_preview(s, trade)


@router.post("", status_code=201, response_model=TradeDetail)
def propose(trade: TradeIn, s: DB):
    try:
        with s.begin():
            result = calc_preview(s, trade)
            require_valid(result)
            tid = save_proposal(s, trade, result["known_salary_delta"])
            return trade_media(s, trade_row(s, tid))
    except (IntegrityError, OperationalError) as exc:
        raise database_conflict(exc) from exc


@router.post("/execute", status_code=201, response_model=LegacyExecution, deprecated=True)
def legacy_execute(trade: TradeIn, s: DB):
    try:
        with s.begin():
            result = calc_preview(s, trade, lock=True)
            require_valid(result)
            tid = save_proposal(s, trade, result["known_salary_delta"])
            move_assets(s, trade, tid)
        return {"trade_id": tid, **result}
    except (IntegrityError, OperationalError) as exc:
        raise database_conflict(exc) from exc


@router.get("/{trade_id}", response_model=TradeDetail)
def get_trade(trade_id: int, s: DB):
    return trade_media(s, trade_row(s, trade_id))


@router.post("/{trade_id}/execute", response_model=TradeDetail)
def execute(trade_id: int, s: DB):
    try:
        with s.begin():
            trade = trade_row(s, trade_id, lock=True)
            if trade["status"] == "completed":
                return trade_media(s, trade_row(s, trade_id))
            if trade["status"] != "proposed":
                raise HTTPException(409, "Only proposed trades can be executed")
            players, picks = assets(s, trade_id, lock=True)
            body = TradeIn(season_id=trade["season_id"], players=players, picks=picks)
            result = calc_preview(s, body, lock=True)
            require_valid(result)
            move_assets(s, body, trade_id)
            return trade_media(s, trade_row(s, trade_id))
    except (IntegrityError, OperationalError) as exc:
        raise database_conflict(exc) from exc


@router.post("/{trade_id}/cancel", response_model=TradeDetail)
def cancel(trade_id: int, s: DB):
    with s.begin():
        trade = trade_row(s, trade_id, lock=True)
        if trade["status"] == "completed":
            raise HTTPException(409, "A completed trade is immutable")
        run(s, "UPDATE trades SET status='cancelled' WHERE id=:id", id=trade_id)
        return trade_media(s, trade_row(s, trade_id))
