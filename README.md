# NBA Front Office

FastAPI and MySQL 8 backend for a B.Tech database project on NBA rosters, contracts, team payroll and simulated multi-team trades.

## Local setup

Use Python 3.12 or 3.13 and MySQL 8.0.16 or newer with InnoDB. Create an empty MySQL database named `nba_front_office` and a restricted application account with access to that schema. Use a dedicated local instance or schema that you control.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On Unix-like systems activate with `source .venv/bin/activate` and copy the sample with `cp .env.example .env`. Set `DATABASE_URL` in `.env`. Percent-encode special characters in the password portion of the URL.

```powershell
python -m alembic upgrade head
python -m scripts.seed_teams
python -m scripts.import_finance --thresholds data/thresholds.2026-27.csv
python -m scripts.import_nba --season 2026-27
python -m uvicorn app.main:app
```

Swagger is at [localhost:8000/docs](http://localhost:8000/docs). Check [health](http://localhost:8000/health) for process status and [ready](http://localhost:8000/ready) for MySQL and schema status.

## Refresh data and test

- Use `--enrich-players` and `--stats` when biography and season totals are needed. Use `--use-cache` to replay fetched data for an observation date.
- Copy the contract and pick CSV templates, fill them from verified sources and run `python -m scripts.import_finance path/to/contracts.csv` and `python -m scripts.import_picks path/to/picks.csv`.
- Run `python -m pytest -q -rs`. Set `TEST_DATABASE_URL` to an empty dedicated MySQL database whose name ends in `_test` to run the integration suite.
- Regenerate public API assets with `python -m scripts.export_api`.

See [frontend handoff](docs/FRONTEND_HANDOFF.md), [database design](docs/DATABASE.md), [data sources](docs/DATA_SOURCES.md), [academic traceability](docs/ACADEMIC_REQUIREMENTS.md) and [demo guide](docs/DEMO_GUIDE.md). The API is intended for local classroom use and has no authentication.
