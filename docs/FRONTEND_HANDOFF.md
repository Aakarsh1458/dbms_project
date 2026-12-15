# Frontend handoff

NBA Front Office is a classroom backend for exploring NBA franchises, players, salaries and simulated roster moves. The frontend owns navigation, accessible interaction, charts and client state. MySQL is the API's data source.

- Use `VITE_API_BASE_URL=http://localhost:8000/api/v1`. Copy [frontend.env.example](frontend.env.example) to the frontend environment.
- Swagger and readiness are at `http://localhost:8000/docs` and `http://localhost:8000/ready`. Both are rooted outside `/api/v1`.
- [API reference](API_REFERENCE.md), [OpenAPI](openapi.json), [TypeScript types](api-types.ts), [Postman collection](NBA-Front-Office.postman_collection.json) and [synthetic examples](api-examples.json) are generated or maintained in this repository.
- [Page specifications](FRONTEND_PAGES.md) cover all 12 pages.

## Fetching and displaying data

List endpoints return arrays. Paginated routes accept `limit` from 1 through 200 and nonnegative `offset`. The default page size is 50. A page shorter than the requested limit ends the list. Filters differ by route. For example, `GET /players?search=guard&position=G&sort=name&limit=25&offset=0` searches player names and filters their position. Reset offset when changing filters. Use `GET /seasons` for season options and send the numeric starting year as `season`.

Display loading, empty and retryable error states separately. A successful empty array can mean a subset has yet to be imported. Currency fields are exact decimal strings in USD or `null`. Display a missing amount as “Unavailable.” Include known salary count alongside roster size in payroll charts. Format decimals for display, and let the backend perform validation and arithmetic. Dates use ISO format.

Display backend-provided headshot and logo URLs. On a failed image load, replace it once with player or franchise initials and provide appropriate alternative text. Use scrollable tables with pinned identifying columns on narrow screens. Keep roster moves and filter controls accessible by keyboard.

## Trade workflow

1. Choose a season and at least two teams. Load each effective roster and its current draft picks.
2. Collect moves as `{ asset_id, from_team_id, to_team_id }` under `players` or `picks`. Call `POST /trades/preview` whenever the proposed assets change.
3. Show roster counts, known incoming and outgoing salary, current and projected payroll, available cap space, errors and warnings per team. Make unavailable numbers visible. Only enable proposal creation when `valid` is true.
4. Persist with `POST /trades`. On confirmation, call `POST /trades/{id}/execute` with an empty body. A proposal can be cancelled through `POST /trades/{id}/cancel`. Completed trades are immutable.
5. Refresh the affected queries after execution. Show a stale-ownership message on 409 and reload asset ownership before retrying. Use `GET /trades/{id}` for ongoing state and completion details.

## Integration checklist

- [ ] Readiness 200 enables integration data. Mock from the synthetic examples when MySQL has no imported records.
- [ ] Season, search and pagination state survive navigation where appropriate.
- [ ] 404 shows a missing record. 409 prompts a refresh or conflict message. 422 maps validation details to fields. 503 offers a retry.
- [ ] Missing salaries, unavailable images, empty datasets and stale proposals all have visible UI states.
- [ ] Trade review requires a deliberate confirmation and exposes validation warnings.
- [ ] The administration page is only used in a trusted classroom environment. The API currently has no authentication.
