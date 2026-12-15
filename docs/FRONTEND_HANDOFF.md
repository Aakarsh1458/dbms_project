# Frontend handoff
Build independently in a separate `frontend/` folder or repository. Suggested React + TypeScript + Vite; no frontend implementation is included. Set `VITE_API_BASE_URL=http://localhost:8000/api/v1`. Backend permits localhost:5173 by default. Use Swagger at `/docs` and `openapi.json` for request models. Response objects for SQL reads are currently dynamic, so the field list below is the working contract. Use loading, empty, error and retry states. Do not call NBA upstream directly. NBA headshots and logos are returned in API responses; provide a fallback on image failure.

| Page | API | Display |
|---|---|---|
| Dashboard | GET /seasons; GET /reports/payroll?season=2026 | season selector, roster counts, known payroll, salary coverage |
| Teams | GET /teams | id, name, abbreviation, city, logo_url |
| Team roster | GET /teams/{id}/roster?season=2026 | player_id, name, position, headshot_url, salary, team_id, season_id |
| Players | GET /players?search=&limit=50&offset=0 | id, name, position, headshot_url; pagination |
| Player profile | GET /players/{id} | player fields, memberships, contracts |
| Draft picks | GET /draft-picks?team_id=... | id, draft_year, round_no, original_team_id, current_team_id |
| Trade history | GET /trades | id, season_id, created_at, status |
| Reports | GET /reports/positions, /reports/salaries, /reports/above-average (each ?season=2026) | charts and tables |
| Admin | POST /players; PUT /players/{id}; DELETE /players/{id} | create/edit/delete player forms |

Payroll fields: team_id, season_id, name, roster_size, known_salaries, known_payroll, simplified_cap_space. Currency USD. Treat null as unavailable, not zero. Cap space is a simplified estimate; known payroll may omit missing salaries. Numeric money may be JSON numbers; never use client math for authorization.

## Trade workflow
Select teams, load respective rosters and picks, move assets between team columns. POST `/trades/preview` with:
```json
{"season_id":2026,"players":[{"asset_id":123,"from_team_id":1,"to_team_id":2}],"picks":[]}
```
IDs above are illustrative. Use actual API IDs. Preview returns ownership_valid, salary_data_complete, missing_salary_player_ids, known_salary_delta (team ID keys), note. Do not label ownership validity as legal NBA trade. Show simulation warning and confirmation before POST `/trades/execute` with same payload. Success includes trade_id; refresh roster/payroll/picks/history. On 409 refresh stale ownership; 404 unknown asset; 422 invalid payload. No proposed-trade persistence or detailed history endpoint yet.

## Definition of done
Responsive pages, keyboard-accessible controls, image fallbacks, frontend CRUD demo for unreferenced player, three report views, trade preview and execution with explicit simulation label. Test loading and missing salaries. Do not hardcode teams or players. No auth implemented; local classroom use only.
