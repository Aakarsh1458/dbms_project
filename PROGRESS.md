# Development progress

| Phase | Delivered | Verification |
| --- | --- | --- |
| 0 · Repository and environment | Local Git on main, Python virtual environment, dependencies and setup | Repository initialized. Required packages were unavailable from PyPI in this workspace. |
| 1 · Database architecture | 15-table normalized model, ER diagrams, data dictionary and functional dependencies | Current SQLAlchemy metadata matches generated MySQL DDL. |
| 2 · MySQL setup | MySQL connection settings and Alembic revisions | Upgrade and downgrade SQL compiled offline. Live migrations are pending. |
| 3 · NBA ingestion | Franchise seed, roster refresh, optional biography and stats, retries and caching | Cache and retry behavior tested. The live import is pending. |
| 4 · Financial data | Sourced contract, pick and threshold importers and official 2026–27 threshold CSV | Official threshold amounts sourced from the NBA. Contract and draft datasets require verified data entry. |
| 5 · Core API | Teams, players, contracts, picks, free agency and CRUD | OpenAPI generated and validation tested. MySQL-backed requests are pending. |
| 6 · Trade machine | Preview, validation, proposal, transactional execution, cancellation and history | Financial projections and invalid ownership tested. Live locks and rollback are pending the MySQL integration run. |
| 7 · SQL analytics | Reporting views, joins, aggregates, nested queries and endpoints | SQL and models compiled. Workbench report execution is pending. |
| 8 · Testing | API and schema unit tests and a dedicated MySQL integration scenario | See [testing](docs/TESTING.md). |
| 9 · Frontend handoff | API reference, 12 page specs, Postman, OpenAPI and TypeScript | Generated assets checked locally. Frontend integration is a separate team deliverable. |
| 10 · Academic submission | Project report, traceability and demo instructions | Live database screenshots and end-to-end demo remain pending. |

The earlier archive was recovered from the local Downloads folder and imported in its own commit. Use `git log --oneline` for milestone commits. The setup provisions a fresh dedicated schema. No remote is configured.
