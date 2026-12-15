# Data dictionary

Consult [the exact MySQL DDL](../sql/schema.sql) for data types and all named constraints. NBA IDs use BIGINT, season IDs are integer starting years and event dates use DATE or TIMESTAMP. Optional biography, salary coverage and threshold fields can be null.

| Table | Keys and indexes | Meaning |
| --- | --- | --- |
| teams | PK id, UNIQUE abbreviation | NBA identity, city, full name and FK to divisions |
| divisions | PK name | Each official division and its conference |
| players | PK id, name index | NBA identity, display name, role and optional physical and draft biography |
| seasons | PK id, UNIQUE label | Season label, four published USD thresholds, provenance and latest complete real roster observation |
| contracts | PK id, unique player and signing team and date range, indexed end date, FKs to players and teams | Original signer, agreement dates, sourced free agency designation and provenance |
| contract_salaries | PK contract_id and season_id, FKs to contracts and seasons | One nonnegative salary per contract and season. Contract deletion cascades to its amounts |
| roster_memberships | PK id, FKs to players, teams and seasons, unique active player and season, team/season index | Real roster history. `joined_on` and `left_on` reflect observations. Jersey is tied to the membership |
| player_statistics | PK player_id and season_id, composite scope, FKs to players and seasons | Nonnegative regular-season totals for games, points, rebounds and assists |
| trades | PK id, FK season_id to seasons | Proposal lifecycle, creation timestamp and optional execution timestamp |
| trade_teams | PK trade_id and team_id, FKs to trades and teams | Participant junction table |
| trade_players | PK trade_id and player_id, FK to players, two composite FKs to trade_teams | Immutable record of the player and both participant roles |
| draft_picks | PK id, unique draft year and round and original team, FKs to teams | Sourced original and actual current owner for a future pick |
| trade_picks | PK trade_id and pick_id, FK to draft_picks, two composite FKs to trade_teams | Immutable record of pick exchange and participant direction |
| simulated_roster | PK player_id and season_id, FKs to players, seasons, teams and trades | Latest simulated team for a player and season |
| simulated_picks | PK pick_id, FKs to draft_picks, teams and trades | Latest simulated owner for a pick |

Entity references use restrictive deletion by default to preserve history. Roster dates and contract ranges are checked. Trade status defaults to proposed and a check restricts valid states. Views derive financial totals and cap space. No database column stores a team logo or player headshot URL.
