"""Seed the 30 franchises from the nba_api package without network calls."""
from app.db import engine
from app.models import Division, Team
from scripts.import_nba import upsert

GROUPS = {
    "Atlantic": ("East", "BOS BKN NYK PHI TOR"),
    "Central": ("East", "CHI CLE DET IND MIL"),
    "Southeast": ("East", "ATL CHA MIA ORL WAS"),
    "Northwest": ("West", "DEN MIN OKC POR UTA"),
    "Pacific": ("West", "GSW LAC LAL PHX SAC"),
    "Southwest": ("West", "DAL HOU MEM NOP SAS"),
}


def run():
    from nba_api.stats.static.teams import get_teams

    franchises = get_teams()
    divisions = {abbr: group for group, (_, members) in GROUPS.items() for abbr in members.split()}
    if len(franchises) != 30 or {row["abbreviation"] for row in franchises} != set(divisions):
        raise ValueError("nba_api franchise abbreviations differ from the documented league division map")
    with engine().begin() as db:
        for name, (conference, _) in GROUPS.items():
            upsert(db, Division, {"name": name, "conference": conference}, ("conference",))
        for row in franchises:
            upsert(db, Team, {"id": row["id"], "abbreviation": row["abbreviation"], "name": row["full_name"],
                              "city": row["city"], "division": divisions[row["abbreviation"]]},
                   ("name", "abbreviation", "city", "division"))
    print(f"Seeded {len(franchises)} NBA franchises")


if __name__ == "__main__":
    run()
