# Architecture

FastAPI serves a modular monolith. Request handling, trade transactions, reporting SQL and offline data imports share one MySQL schema. The browser reads the backend's cached data and media URLs.

```mermaid
flowchart TD
  UI["Independent frontend"] --> API["FastAPI routes"]
  API --> Trade["Trade validation and execution"]
  API --> Reports["Roster and reporting queries"]
  Trade --> DB["MySQL tables"]
  Reports --> Views["MySQL views"]
  Views --> DB
  Fetch["NBA endpoints"] --> Import["Import commands"]
  CSV["Sourced CSV files"] --> Import
  Import --> DB
```

- `app/models.py` declares the normalized SQLAlchemy model. Alembic migrations capture immutable SQL snapshots, and `sql/schema.sql` is generated from the current model for Workbench and assessment.
- `app/core_api.py` exposes resource routes. CRUD uses SQLAlchemy sessions. Views and report SQL use parameterized statements.
- `app/trades.py` manages proposal lifecycle and atomic writes to simulation ownership. The API holds locks while checking and applying ownership and roster changes.
- `scripts/` imports NBA roster data and independently sourced financial records. Requests read MySQL. NBA requests and retries run in the scripts.
- `scripts/export_api.py` generates OpenAPI, Postman and TypeScript integration assets from the running route definitions.
