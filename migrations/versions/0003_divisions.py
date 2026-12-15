"""Normalize the franchise division-to-conference dependency."""
from pathlib import Path

from alembic import op
from sqlalchemy import CheckConstraint, Column, String, table, column

revision = "0003_divisions"
down_revision = "0002_roster_watermark"
branch_labels = None
depends_on = None

DIVISIONS = {
    "Atlantic": "East", "Central": "East", "Southeast": "East",
    "Northwest": "West", "Pacific": "West", "Southwest": "West",
}


def upgrade():
    op.create_table(
        "divisions",
        Column("name", String(20), primary_key=True),
        Column("conference", String(8), nullable=False),
        CheckConstraint("conference IN ('East','West')", name="ck_division_conference"),
    )
    divisions = table("divisions", column("name", String(20)), column("conference", String(8)))
    op.bulk_insert(divisions, [{"name": name, "conference": conference} for name, conference in DIVISIONS.items()])
    op.create_foreign_key("fk_team_division", "teams", "divisions", ["division"], ["name"])
    op.drop_column("teams", "conference")
    snapshot = Path(__file__).resolve().parents[1] / "sql" / "0003_divisions" / "team_profiles.sql"
    op.execute(snapshot.read_text(encoding="utf-8").strip().rstrip(";"))


def downgrade():
    op.execute("DROP VIEW team_profiles")
    op.add_column("teams", Column("conference", String(8)))
    op.execute("UPDATE teams t JOIN divisions d ON d.name=t.division SET t.conference=d.conference")
    op.drop_constraint("fk_team_division", "teams", type_="foreignkey")
    op.drop_table("divisions")
