# Testing

Run `python -m pytest -q -rs` from the repository root.

The local run passed 20 tests. One MySQL integration test was skipped because TEST_DATABASE_URL was not configured. The network-independent suite checks request validation, the readiness error response, pagination bounds, salary and roster projections, invalid ownership, ingestion retry and cache behavior, and SQLAlchemy model consistency with the published MySQL DDL. The schema scripts were also compiled with the MySQL dialect and rendered through both Alembic migration directions in offline mode.

To run the MySQL integration test, supply `TEST_DATABASE_URL` using a schema ending in `_test`. The test refuses a nonempty schema and requires it to differ from the active application database. It applies all migrations, seeds synthetic records, runs the API tests and downgrades the schema on completion. Use a restricted test database account.

The integration scenario verifies duplicate import prevention, foreign-key deletion protection, salaries, transaction rollback after the first simulated write, completed-trade replay, stale ownership, historical roster changes, report results and pagination.

A listening MySQL server and connectivity to PyPI and NBA Stats were unavailable in the development workspace. The runnable tests used previously cached Python 3.12 dependencies. Live imports, MySQL execution and frontend integration are pending.
