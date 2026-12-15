# Frontend page specifications

All endpoint paths below are relative to `/api/v1`.

| Page | Inputs and API | Main content and acceptance |
| --- | --- | --- |
| League dashboard | Season picker via `GET /seasons`, then `GET /dashboard?season=2026` | Franchise and player totals, known salary coverage, top salaries and a team payroll bar chart. Recent simulated trades link to history. |
| Teams directory | `GET /teams` with conference, division, search and offset | Team cards with abbreviation, logo and division. Selecting a row opens its team page. |
| Team details | `GET /teams/{id}` and roster, payroll, contracts, draft-picks and trades subroutes | Tabs for roster, payroll, contract signings, picks and trades. Payroll follows effective roster ownership. Team contracts list original signings. |
| Players directory | `GET /players` with search, position, sort, limit and offset | Name, headshot, position and profile link. Reset offset for filter changes. Keep a cursor-independent way to return to the list. |
| Player profile | Player detail and contracts, history and statistics subroutes | Show biography, annual salary rows, real membership history and a labelled simulation timeline. Stats show season totals when imported. |
| Contract explorer | `GET /contracts` and `GET /contracts/{id}` | Search by linked player or signing team. Show season-specific salaries, sources, expiry dates and free agency designation. |
| Trade machine | Team rosters, picks and trade preview, propose, execute and cancel | Support at least two teams and multi-team assets. Render validation messages and lost ownership conflicts. |
| Trade history | `GET /trades` and `GET /trades/{id}` | Show proposal, completed and cancelled states, participants, movements and execution timestamp. |
| Draft assets | `GET /draft-picks` and `GET /draft-picks/{id}` | Filters by draft year or effective owner. Show original, imported and simulated ownership when they differ. |
| Free agency | `GET /free-agents`, `GET /free-agents/upcoming`, `GET /contracts/expiring` | Tables for verified designations and expiring contracts. Upcoming and expiring accept a date cutoff. |
| Reports and analytics | `GET /reports/{report}` with season picker | Compare payroll with cap, show roster composition stacked by position and report above-average salaries. Include data coverage. |
| Administration | Player and contract CRUD | Form validation for dates, exact dollar inputs and IDs. Require confirmation before deleting and display 409 for dependent player records. |
