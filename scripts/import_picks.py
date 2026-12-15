"""Refresh sourced original and current pick ownership without touching simulations."""
import argparse
import logging
from datetime import date

from app.db import engine
from app.models import DraftPick
from scripts.import_finance import records
from scripts.import_nba import upsert


def run(path):
    seen = set()
    with engine().begin() as connection:
        for row in records(path):
            values = {key: int(row[key]) for key in ("draft_year", "round_no", "original_team_id", "current_team_id")}
            key = (values["draft_year"], values["round_no"], values["original_team_id"])
            if key in seen or not row["source"].strip():
                raise ValueError("Each pick must occur once and include a source")
            seen.add(key)
            values.update(source=row["source"].strip(), retrieved_on=date.fromisoformat(row["retrieved_on"]))
            upsert(connection, DraftPick, values, ("current_team_id", "source", "retrieved_on"))
    logging.info("Processed %d draft picks", len(seen))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    run(parser.parse_args().csv)
