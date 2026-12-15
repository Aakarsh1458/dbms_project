# API reference

The complete route, parameter, request and response schemas are in [openapi.json](openapi.json). The generated [TypeScript types](api-types.ts) include response and request types by HTTP method and path. Use [synthetic examples](api-examples.json) to mock the API. Send JSON for routes with a request body.

## Conventions

The base path is `/api/v1` except for the system endpoints. IDs are positive integers, and a season is the starting year such as `2026`. Where accepted, omitted `season` uses the configured NBA season. Paged lists use `limit` and `offset` and return arrays. Dates are ISO strings. Currency is a decimal string in USD. A missing amount is `null`. Successful mutations return 200 or, for new records, 201. Standard error bodies use `detail` with a message or a field-level array for 422.

| Method and path | Inputs | Successful result |
| --- | --- | --- |
| GET /health | None | Process status |
| GET /ready | None | MySQL and schema status, or 503 |
| GET /docs, /redoc, /openapi.json | None | Swagger, ReDoc or machine-readable OpenAPI |
| GET /dashboard | season | Counts, salary rankings, cap utilization and recent completed simulations |
| GET /seasons | None | Seasons, published thresholds and roster observation date |
| GET /teams | conference, division, search, limit, offset | Teams with derived logos |
| GET /teams/{team_id} | Team ID | Team profile |
| GET /teams/{team_id}/roster | Team ID, season | Effective roster and player salaries |
| GET /teams/{team_id}/payroll | Team ID, season | Known payroll, salary coverage and cap position |
| GET /teams/{team_id}/contracts | Team ID, limit, offset | Contracts originally signed by the team |
| GET /teams/{team_id}/draft-picks | Team ID, limit, offset | Picks currently owned in the simulation |
| GET /teams/{team_id}/trades | Team ID, limit, offset | Trade summaries involving the team |
| GET /players | search, position, sort, limit, offset | Players with derived headshots. Sort values `name`, `-name`, `id` |
| GET /players/{player_id} | Player ID | Player profile with contracts and real memberships |
| GET /players/{player_id}/contracts | Player ID, limit, offset | Contracts with annual salaries |
| GET /players/{player_id}/history | Player ID | Real membership and simulation event arrays |
| GET /players/{player_id}/statistics | Player ID | Imported per-season totals |
| POST /players | PlayerIn | Created player ID, 201 |
| PATCH /players/{player_id} | PlayerPatch | Updated player ID |
| PUT /players/{player_id} | PlayerFields | Replaces the editable profile fields. Deprecated prototype route |
| DELETE /players/{player_id} | Player ID | Deleted ID. Existing dependent records return 409 |
| GET /contracts | player_id, team_id, limit, offset | Contracts with annual salaries |
| GET /contracts/{contract_id} | Contract ID | Contract with annual salaries |
| POST /contracts | ContractIn | Created contract with salary rows, 201 |
| PATCH /contracts/{contract_id} | ContractPatch | Updated contract. A supplied salaries array replaces the entire salary schedule |
| DELETE /contracts/{contract_id} | Contract ID | Deleted ID. Annual salary rows cascade |
| GET /contracts/expiring | through, limit, offset | Active contracts sorted by expiry |
| GET /free-agents | season, limit, offset | Latest expired contracts with verified designations and no imported active membership |
| GET /free-agents/upcoming | through, limit, offset | Future expiries with a verified designation |
| GET /draft-picks | team_id, draft_year, limit, offset | Original, imported and effective ownership |
| GET /draft-picks/{pick_id} | Pick ID | Pick provenance and ownership |
| GET /trades | season, status, limit, offset | Proposals and asset details with media, newest first |
| GET /trades/{trade_id} | Trade ID | Participants, asset moves and lifecycle state |
| POST /trades/preview, /trades/validate | TradeIn | Read-only validation and financial projections |
| POST /trades | TradeIn | Saved proposal with assets, 201 |
| POST /trades/{trade_id}/execute | Trade ID, empty body | Completed trade. Retried calls return the existing completed record |
| POST /trades/{trade_id}/cancel | Trade ID, empty body | Cancelled proposal. Completed trades return 409 |
| POST /trades/execute | TradeIn | One-transaction prototype convenience route, 201. Deprecated |
| GET /reports/payroll, /reports/cap-space | season | Team financial positions |
| GET /reports/roster-composition, /reports/positions | season | Player counts by team and position. Positions alias is deprecated |
| GET /reports/salaries | season | COUNT, SUM, AVG, MIN and MAX for known salaries |
| GET /reports/above-average-salaries, /reports/above-average | season, limit, offset | Players above league average. Short alias is deprecated |
| GET /reports/trade-history | season, limit, offset | Completed trades with media and per-kind asset counts |
| GET /reports/contract-expiry | season | Contracts expiring by the target season's June cutoff |

Unknown resources return 404. Stale ownership or conflicting writes return 409 when applying a trade. A preview uses 200 with `valid: false` for rule or ownership failures. Unknown asset IDs return 404. Clients can treat a database 503 as retryable. Documentation URLs are listed at the server root.
