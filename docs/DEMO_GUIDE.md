# Demo guide

1. Start MySQL and the backend using the root README. Confirm readiness, then open Swagger.
2. Show MySQL's table and FK definitions for teams, players, contracts and roster memberships. Explain why annual salaries have their own composite-key table.
3. Seed franchises and import NBA rosters. Open the teams and player views. Include the import observation date when describing the roster.
4. Load the published season thresholds and a small set of verified contracts and pick ownership. Keep synthetic examples confined to a dedicated demo database and label them clearly.
5. Use the Swagger player routes to create, read, patch and delete an unreferenced synthetic player. Show the SQL equivalent in `sql/queries.sql`.
6. Preview a two-team exchange and explain the salary coverage and roster projections. Save the proposal and execute it by ID. Open trade history and verify that the new effective roster differs from the imported roster history. Try a stale proposal to demonstrate the conflict.
7. Show the payroll, salary summary and roster composition reports. Compare a missing salary with a recorded zero.
8. Walk through the frontend handoff or the teammate's integrated UI. For database screenshots, capture actual queries and responses from the running demo instance.
