# Database

MySQL 8.0.16 or later is required for enforced CHECK constraints. Use InnoDB with UTF-8. Financial amounts use DECIMAL(15,2) and USD. Unknown salaries are represented by missing annual salary rows and surface as NULL in reports. Two competing salary rows for the same player and season are treated as ambiguous.

The schema contains 15 tables. The base relationship diagram is in [ER_DIAGRAM.md](ER_DIAGRAM.md), attributes and constraints are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md) and functional dependencies are in [NORMALIZATION.md](NORMALIZATION.md).

## Relational schema

Primary keys are bold. FK destinations are listed in the data dictionary.

| Relation | Attributes |
| --- | --- |
| teams | **id**, name, abbreviation, city, division |
| divisions | **name**, conference |
| players | **id**, name, position, height_inches, weight_lbs, birth_date, country, draft_year, draft_round, draft_number |
| seasons | **id**, label, salary_cap, luxury_tax, first_apron, second_apron, source, retrieved_on, roster_observed_on |
| contracts | **id**, player_id, signing_team_id, start_date, end_date, free_agency_type, source, retrieved_on |
| contract_salaries | **contract_id, season_id**, salary |
| roster_memberships | **id**, player_id, team_id, season_id, joined_on, left_on, jersey, active_player (generated) |
| player_statistics | **player_id, season_id**, games, points, rebounds, assists |
| trades | **id**, season_id, created_at, executed_at, status |
| trade_teams | **trade_id, team_id** |
| trade_players | **trade_id, player_id**, from_team_id, to_team_id |
| draft_picks | **id**, draft_year, round_no, original_team_id, current_team_id, source, retrieved_on |
| trade_picks | **trade_id, pick_id**, from_team_id, to_team_id |
| simulated_roster | **player_id, season_id**, team_id, trade_id |
| simulated_picks | **pick_id**, team_id, trade_id |

## Installation and maintenance

Use `python -m alembic upgrade head` for setup. The first migration targets an empty schema with versioned SQL. Later migrations add the roster snapshot date and normalize divisions. An independently created prototype schema must be kept in its own database. Set up a fresh dedicated schema for this revision and re-import the source data.

`sql/schema.sql` and `sql/views.sql` are available for academic inspection and standalone SQL demonstrations. Use one setup method per database. The combined manual DDL creates the current tables and views but does not create Alembic's version table. `python -m scripts.export_schema` regenerates the current DDL. The review history remains in the migration files.
