# Academic requirements traceability

| Requirement | Implementation | Demonstration |
| --- | --- | --- |
| Five entities and four relationships | 15 tables and the ER diagram in [ER_DIAGRAM.md](ER_DIAGRAM.md) | Open the model and inspect the team, player, contract, roster and trade relationships. |
| Primary and foreign keys | All base tables have PKs. Relationship constraints are in [schema.sql](../sql/schema.sql) | Use Workbench to inspect composite keys in contract salaries and trade associations. |
| NOT NULL, UNIQUE, CHECK and DEFAULT | Required names, unique abbreviations and active player-seasons, contract date and salary checks, proposed status default | Run the player and contract examples. Attempt a duplicate ID and try a contract with an invalid end date. |
| 1NF, 2NF and 3NF | [Functional dependencies](NORMALIZATION.md), annual salary rows, normalized divisions and views for calculated payroll | Trace one contract through two salary years and derive a franchise's conference through its division. |
| CRUD | Player and contract resources and [queries.sql](../sql/queries.sql) | Create, read, patch and delete a synthetic unreferenced player in a dedicated test database. |
| Three join queries | INNER roster join, LEFT salary coverage join, RIGHT team coverage join | Run the labelled queries in Workbench. |
| COUNT, SUM, AVG, MIN, MAX | Salary summary report and SQL demonstration | Open `GET /api/v1/reports/salaries?season=2026` with imported annual amounts. |
| Two nested queries | League and team above-average salary filters in `queries.sql` | Compare league-wide ranking with the correlated team threshold. |
| Two views | Real and effective roster, salary, payroll, cap position, expiry, pick ownership and team profile views | Query `active_roster` and `team_cap_position` before and after a simulation. |
| Three reports | Payroll, roster composition, contract expiry and draft ownership in [reports.sql](../sql/reports.sql) | Run the reports in MySQL or call the matching API report routes. |
| Transactions and concurrency | Proposal, ownership validation, ordered locks, execution and rollback in `app/trades.py` | Preview, execute, then attempt to trade the stale assets. Run the MySQL integration test for forced rollback. |
| Functional application | Backend plus an independently developed frontend | Start the backend and use the Swagger demo. The frontend teammate can integrate using [the handoff](FRONTEND_HANDOFF.md). |

The live MySQL run and frontend integration are required for final academic demonstration.
