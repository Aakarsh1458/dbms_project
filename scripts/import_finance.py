"""Import sourced contracts and season thresholds from CSV."""
import argparse
import csv
import logging
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.db import engine
from app.models import Contract, ContractSalary, Season
from app.schemas import ContractIn
from scripts.import_nba import upsert

LOG = logging.getLogger(__name__)


def records(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def start_season(connection, year):
    upsert(connection, Season, {"id": year, "label": f"{year}-{(year + 1) % 100:02d}"}, ("label",))


def run(path):
    count = 0
    seen = set()
    with engine().begin() as connection:
        for row in records(path):
            year = int(row["season_id"])
            incoming = ContractIn.model_validate({
                **row, "free_agency_type": row.get("free_agency_type") or None,
                "salaries": [{"season_id": year, "salary": row["salary"]}] if row["salary"] else [],
            })
            values = incoming.model_dump(exclude={"salaries"})
            identity = {key: values[key] for key in ("player_id", "signing_team_id", "start_date", "end_date")}
            key = (*identity.values(), year)
            if key in seen:
                raise ValueError("CSV contains duplicate annual contract rows")
            seen.add(key)
            start_season(connection, year)
            upsert(connection, Contract, values, ("source", "retrieved_on", "free_agency_type"))
            contract_id = connection.execute(select(Contract.id).filter_by(**identity)).scalar_one()
            if incoming.salaries:
                upsert(connection, ContractSalary,
                       {"contract_id": contract_id, "season_id": year, "salary": incoming.salaries[0].salary},
                       ("salary",))
            count += 1
    LOG.info("Processed %d contract-season rows", count)


def thresholds(path):
    count = 0
    with engine().begin() as connection:
        for row in records(path):
            year = int(row["season_id"])
            source = row["source"].strip()
            amounts = [Decimal(row[key]) for key in ("salary_cap", "luxury_tax", "first_apron", "second_apron")]
            if not source or amounts != sorted(amounts) or any(not value.is_finite() or value < 0 for value in amounts):
                raise ValueError("Thresholds must be finite, nonnegative and ordered. A source is required.")
            values = dict(zip(("salary_cap", "luxury_tax", "first_apron", "second_apron"), amounts))
            values.update(source=source, retrieved_on=date.fromisoformat(row["retrieved_on"]))
            upsert(connection, Season, {"id": year, "label": f"{year}-{(year + 1) % 100:02d}", **values}, tuple(values))
            count += 1
    LOG.info("Processed %d threshold rows", count)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--thresholds", action="store_true")
    args = parser.parse_args()
    (thresholds if args.thresholds else run)(args.csv)
