# NBA Front Office project report

## Abstract

NBA Front Office is an academic roster and salary management backend. It stores franchises, players, historical roster observations and contract salaries in MySQL. The backend supports financial reporting and atomic simulated trades of players and future draft picks.

## Method

A normalized relational model separates league, employment and transaction data. Foreign keys enforce valid references, unique keys prevent duplicate annual salary rows and active roster entries, and checks protect dates and statuses. Explicit SQL views calculate team payroll and cap position without duplicating computed totals in base tables.

The ingestion commands refresh real franchises and roster observations from NBA sources. Financial imports accept dated, sourced contract and pick CSVs. Simulation writes affect dedicated ownership records and completed trade events. A trade transaction acquires locks, validates current state and records all changes together. Preview reads the same effective state without writing.

## Results and demonstration

Swagger and the generated integration assets expose the application operations. SQL scripts cover joins, nested queries, aggregates and dashboard reports. The accompanying tests cover API validation, financial projection and model-to-DDL consistency. Database-backed CRUD, roster syncing and forced rollback are exercised by the integration suite when a dedicated MySQL test schema is supplied. Follow the demo guide for the live presentation and the traceability document for evaluation.

## Scope

The local classroom simulator uses configurable roster and salary rules. Exact NBA collective bargaining and protections on draft assets are future work. Financial coverage depends on the verified import data. The frontend is an independent team deliverable.
