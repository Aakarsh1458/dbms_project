# NBA Front Office · Frontend guide

This is the React client in `frontend/`. For backend installation, see the [project README](../README.md). The [page specifications](../docs/FRONTEND_PAGES.md), [API reference](../docs/API_REFERENCE.md) and [OpenAPI document](../docs/openapi.json) describe the server contract.

![Demo league overview with salary cap comparison and roster mix](dashboard.png)

## Run locally

From the repo root, use a current Node.js release compatible with Vite 8. Development was tested with Node 26 and npm 12.

```bash
cd frontend
npm ci
npm run dev
```

- [Demo](http://localhost:5286/?demo=1) uses local fictional fixtures. No database or network data is required. Trade selections are interactive. Saving, executing, cancelling and administration writes are disabled.
- [Live](http://localhost:5286/) reads the API. If the backend is unavailable, the screen shows an error and a retry button. Use **Try demo** to switch explicitly.
- Vite uses port 5286 with strict port selection. Stop a conflicting server or choose another port with `npm run dev -- --port 5287` and update the browser test URL accordingly.

## Connect FastAPI

1. Start the backend separately with a populated development database. Confirm [readiness](http://localhost:8000/ready) returns HTTP 200. See [Swagger](http://localhost:8000/docs) for individual requests.
2. The default development configuration proxies browser requests from `/api/` to `http://127.0.0.1:8000/api/`. The API prefix is `/api/v1`. No local configuration file is needed. The same proxy is selected when `frontend/.env` matches [the frontend example](../docs/frontend.env.example).
3. For a different backend set `VITE_API_BASE_URL` in `frontend/.env` to its full API prefix without a trailing slash, then restart Vite. A cross-origin API must allow the actual frontend origin. Never place database passwords or other secrets in Vite variables.
4. Check these requests while both servers are running.

```bash
curl -f http://localhost:8000/ready
curl -f http://localhost:5286/api/v1/seasons
curl -f 'http://localhost:5286/api/v1/teams?limit=200'
curl -f 'http://localhost:5286/api/v1/dashboard?season=2026'
```

Use an imported starting year in the dashboard request. If seasons are empty, import season data first. Teams and player records alone will not populate salaries, contracts or picks. See [data sources](../docs/DATA_SOURCES.md).

## Five-minute demonstration

1. Open [Overview](http://localhost:5286/?demo=1). Select Chicago on the payroll chart to see incomplete coverage. Try **Customize overview**, expand a panel and toggle the theme.
2. Press **Ctrl K** or **⌘ K** to find a page, team or player. Use the arrow keys and Enter to select a result. Escape dismisses dialogs. Opening team and player profiles populates the four recent entries.
3. Open [Players](http://localhost:5286/?demo=1&page=players). Use the eye for a quick view, the star for the dashboard watchlist and the scales for a comparison. Select two to four players and open **Compare players**. The grid and list controls switch layouts. List sorting applies to the current page. Use the main Sort by field for server-side player sorting.
4. Open [Trade machine](http://localhost:5286/?demo=1&page=machine). Drag Marcus Reed to Denver or choose DEN from the menu. Send Isaiah Ellis to Boston. Try undo, redo, save draft, reload and restore. The demo illustrates payroll effects using synthetic whole-dollar amounts only. It cannot approve or submit a trade.
5. In [Analytics](http://localhost:5286/?demo=1&page=reports), select two teams for cap comparison, expand a conference breakdown, then load the salary distribution. Try CSV export and the browser print dialog. On a real database use a development instance for the write checks below.

## Preferences and additional reports

- The default theme is dark. The sun or moon toggles appearance. The desktop panel icon collapses navigation. Both choices are shared between demo and live modes.
- The browser stores favorites, recent profiles, comparison selections, directory layouts, filters and hidden widgets in local storage. These are scoped to demo or live mode. The bookmark saves one filter preset per directory and tab. Saved on page filters the visible directory page. The dashboard watchlist links to favorites across pages.
- Save draft keeps **one draft per season per mode**. Saving again replaces that draft. Up to 50 edits including the initial state are retained during the current trade-building session. Restoring a draft requests a fresh preview when assets are present. Recheck asset ownership before submitting. Clear site data to reset local preferences and drafts. They do not sync across browsers or accounts.
- Compare players uses the existing player statistics endpoint for each selection. The chart scales games, points, rebounds and assists independently to the highest selected total for the season. Read the adjacent table for absolute values. Missing season data is omitted from the chart.
- Cap gauges use known payroll divided by salary cap. Incomplete salary coverage gives only a lower bound. Salary distribution is requested on demand in batches of four team roster reads. Missing salaries are excluded, and bucket boundaries are inclusive at the lower end. The CSV button exports the indicated visible report rows, including only scalar data columns. Print uses the current report view.
- Live mode uses image URLs supplied by FastAPI. Demo players are fictional and use initials. No external image downloads or NBA credentials are required for the demo.


## Where things live

| File | Responsibility |
| --- | --- |
| `index.html`, `main.jsx` | Entry point, navigation, query state, views, trade controls and admin editors |
| `api.js` | Request dispatch, 12-second timeout, query parameters, error parsing and demo write guard |
| `demo.js` | Synthetic teams, rosters, contracts, picks and example responses |
| `Components.jsx` | Page headers, directory cards, player and team profiles, responsive comparison lists and empty states |
| `Workspace.jsx` | Global search, dialogs, notifications, preferences, comparison and dashboard controls |
| `Reports.jsx` | Report exports, salary buckets, cap comparison, drag and drop and trade draft history |
| `Charts.jsx` | Payroll comparison, position ring and labeled amount bars |
| `CountUp.jsx` | React Bits animated counters, distributed with [the component license](ReactBits-LICENSE.md) |
| `style.css`, `visuals.css`, `interface.css`, `premium.css` | Base layout, responsive navigation, chart and dashboard styles |
| `vite.config.js` | Development port and API proxy |
| `smoke.mjs`, `interactions.mjs`, `trade-flow.mjs` | Layout checks, demo workflows and intercepted API request tests |

Navigation uses normal links and URL query parameters. `page` selects the screen, `id` opens a record, `tab` chooses a subview and `season` holds the starting year. The latest season is selected by default. Browser Back restores prior filters. Directory filters reset `offset` and use 25 rows per page. Team sublists and trade pick lists request up to 200 records. TanStack Query caches requests within the current document for 15 seconds. Following a link loads a new document. No application state is stored in the database by demo mode.

## Screens and data

| Screen | API reads and behavior |
| --- | --- |
| Overview | `/dashboard` and `/reports/roster-composition` show coverage, top salaries, payroll, positions and recent simulations. |
| Teams | `/teams` supplies franchise cards. Select a team to view roster, payroll, original contracts, draft picks or trades. |
| Players | `/players` supports name, position and sort. Individual records include contracts and memberships. History and statistics load separately. |
| Contracts | Search by player ID or signing team using `team_id`. Open a contract for annual salaries, source and end date. |
| Trade machine and history | Roster and pick subroutes supply assets. `/trades` lists proposals and completed or cancelled simulations. |
| Draft assets | `/draft-picks` filters by year or effective owner. Original, imported and simulated owners may differ. |
| Free agency | `/free-agents`, `/free-agents/upcoming` and `/contracts/expiring` separate designated free agents from upcoming expirations. |
| Analytics | `/reports/payroll`, `/reports/roster-composition` and `/reports/above-average-salaries` compare teams for the chosen season. |
| Administration | Create, load, edit or delete player and contract records. Contract edits replace the submitted salary schedule. Deletions require confirmation. |

## Reading the charts

- Payroll bars rank known payroll, six teams at a time. The dashboard shows the first six. Analytics provides paging and the full list. Select a bar by click or keyboard to see exact amounts and coverage, then follow the detail link to team payroll. The dashed line marks a shared salary cap when one is available. Stripes mark partial coverage. Missing amounts show as unavailable. Partial payroll cannot establish remaining cap space.
- The roster ring groups imported counts by position. The legend gives exact counts and rounded percentages. The Positions tab adds a team breakdown. Hybrid positions keep their own labels.
- Amount bars compare salaries, thresholds or current and projected payroll against the largest displayed amount. The backend supplies the money values and validation decisions. The client scales the graphics and formats USD. Missing projections stay unavailable. The demo computes example projections locally and never authorizes a trade.
- The sample data is fictional. API-provided logos and headshots fall back to initials if unavailable.

## Verify writes in an isolated classroom database

The backend has no authentication. Keep it on a trusted local network. Use disposable test records for these checks.

1. Select two or more teams. Route players and draft picks to their destinations. Changing team selection clears the moves. Each change to a nonempty proposal calls `POST /trades/preview` with `season_id`, `players` and `picks`. Each move contains `asset_id`, `from_team_id` and `to_team_id`.
2. Verify warnings, roster limits, incoming and outgoing salaries and cap impact. A valid preview enables `POST /trades`. Review the saved proposal before confirming execution or cancellation. Both actions send an empty POST to the corresponding trade subroute.
3. Verify ownership after execution and confirm completed trades have no mutation controls. For a 409, reload ownership and rebuild the affected selection. Validation errors show the field path when supplied by the server.
4. Test player and contract creation, editing and deletion independently. Confirm decimal strings round-trip and that dependent records block deletion as expected.

## Build and test

```bash
# From frontend/, with the dev server running in another terminal
npx playwright install chromium
npm test
npm run build
```

The browser suite uses demo mode at desktop and mobile widths. It checks navigation targets, chart selection, mobile menu focus and Escape, profile stats, contract filters, trade preview and reset controls, horizontal overflow and browser errors. An additional Playwright test intercepts requests in live mode to exercise proposal creation, confirmation and a simulated 409. No test writes to a real database. Build output goes to `dist/`. The development proxy is not bundled into static builds. Set `VITE_API_BASE_URL=/api/v1` before building for a same-origin reverse proxy, or configure an explicit backend URL and CORS. Without an override the static build targets the browser machine's localhost on port 8000.
