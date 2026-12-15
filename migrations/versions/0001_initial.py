"""Create the initial MySQL tables and reporting views."""

from pathlib import Path

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None
SQL = Path(__file__).resolve().parents[1] / "sql" / revision

TABLES = (
    "simulated_picks", "simulated_roster", "trade_picks", "trade_players",
    "trade_teams", "trades", "draft_picks", "player_statistics",
    "roster_memberships", "contract_salaries", "contracts", "seasons",
    "players", "teams",
)
VIEWS = (
    "draft_asset_ownership", "expiring_contracts", "team_cap_position",
    "team_payroll", "roster_salaries", "player_salaries", "active_roster",
    "real_active_roster",
)


def upgrade():
    for name in ("schema.sql", "views.sql"):
        for statement in (SQL / name).read_text(encoding="utf-8").split(";"):
            if statement.strip():
                op.execute(statement.strip())


def downgrade():
    for name in VIEWS:
        op.execute(f"DROP VIEW {name}")
    for table in TABLES:
        op.drop_table(table)
