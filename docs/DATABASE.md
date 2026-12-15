# Database design and academic mapping
11 base tables. ER relationships (1:N unless junction): teams -> roster_memberships <- players; seasons -> roster_memberships; players -> contracts <- teams; contracts -> contract_salaries <- seasons; seasons -> trades; trades -> trade_teams <- teams; trades -> trade_players <- players; trades -> trade_picks <- draft_picks; teams -> draft_picks (original and current roles). Trade asset rows reference participating teams using composite foreign keys.

```mermaid
erDiagram
TEAMS ||--o{ ROSTER_MEMBERSHIPS : hosts
PLAYERS ||--o{ ROSTER_MEMBERSHIPS : joins
SEASONS ||--o{ ROSTER_MEMBERSHIPS : dates
PLAYERS ||--o{ CONTRACTS : signs
TEAMS ||--o{ CONTRACTS : signs
CONTRACTS ||--o{ CONTRACT_SALARIES : schedules
SEASONS ||--o{ CONTRACT_SALARIES : applies
SEASONS ||--o{ TRADES : contains
TRADES ||--o{ TRADE_TEAMS : includes
TEAMS ||--o{ TRADE_TEAMS : participates
TRADES ||--o{ TRADE_PLAYERS : moves
PLAYERS ||--o{ TRADE_PLAYERS : transferred
TEAMS ||--o{ DRAFT_PICKS : owns
TRADES ||--o{ TRADE_PICKS : moves
DRAFT_PICKS ||--o{ TRADE_PICKS : transferred
```
1NF: atomic columns, one row per asset or salary year. 2NF: annual salary depends on both contract and season, trade assets depend on trade and asset. 3NF: team/player names kept in entity tables, salary cap in seasons; calculated payroll kept in views. Image URLs are stored for frontend convenience and the generated active_player column enforces uniqueness (deliberate derived attributes). No duplicated roster team on player. Current pick ownership is maintained transactionally with history. Full academic proof and database screenshots remain to be produced after integration testing.

Schema: `sql/schema.sql`; SQL demonstration: `sql/queries.sql`. Includes all requested constraint types, three join types, five aggregate functions, two subqueries, three views and reports. CRUD demonstrated via player API. Trade execution uses a transaction and row locks. Missing salary is not a zero salary. For academic demo, use a dedicated disposable database and verified data or clearly labelled synthetic fixtures.
