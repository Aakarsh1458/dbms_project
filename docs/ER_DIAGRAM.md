# Entity relationships

```mermaid
erDiagram
  DIVISIONS ||--o{ TEAMS : groups
  TEAMS ||--o{ ROSTER_MEMBERSHIPS : hosts
  PLAYERS ||--o{ ROSTER_MEMBERSHIPS : plays
  SEASONS ||--o{ ROSTER_MEMBERSHIPS : groups
  PLAYERS ||--o{ CONTRACTS : signs
  TEAMS ||--o{ CONTRACTS : signs
  CONTRACTS ||--o{ CONTRACT_SALARIES : schedules
  SEASONS ||--o{ CONTRACT_SALARIES : describes
  PLAYERS ||--o{ PLAYER_STATISTICS : records
  SEASONS ||--o{ PLAYER_STATISTICS : defines
```

```mermaid
erDiagram
  SEASONS ||--o{ TRADES : contains
  TRADES ||--o{ TRADE_TEAMS : includes
  TEAMS ||--o{ TRADE_TEAMS : participates
  TRADES ||--o{ TRADE_PLAYERS : transfers
  PLAYERS ||--o{ TRADE_PLAYERS : moves
  TRADES ||--o{ TRADE_PICKS : transfers
  DRAFT_PICKS ||--o{ TRADE_PICKS : moves
  TEAMS ||--o{ DRAFT_PICKS : owns
  TRADES ||--o{ SIMULATED_ROSTER : last_moves
  TRADES ||--o{ SIMULATED_PICKS : last_moves
```

Each trade move belongs to exactly one trade and references two teams from that trade's participant set. The unique real roster rule allows at most one active record for a player in a season. A player-season or draft pick can have at most one current simulation override. Import history and completed trade events are append-only through the relevant application workflows.
