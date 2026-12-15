# NBA Front Office

FastAPI and MySQL 8 backend for a B.Tech DBMS project on NBA rosters, contracts, payroll and simulated trades. A teammate builds the frontend from the API contract.

## Local setup

1. Use Python 3.13 and MySQL 8.0.16 or later. From the repository root, create a virtual environment with `python -m venv .venv`.
2. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash.
3. Run `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env`. Point `DATABASE_URL` to a dedicated MySQL schema owned by this project and set its credentials locally.

The work log is in [PROGRESS.md](PROGRESS.md).
