"""Record the most recently accepted observation for each NBA season."""
from alembic import op
from sqlalchemy import Column, Date

revision = "0002_roster_watermark"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("seasons", Column("roster_observed_on", Date))
    op.execute("UPDATE seasons s SET roster_observed_on=(SELECT "
               "GREATEST(MAX(r.joined_on),COALESCE(MAX(r.left_on),MAX(r.joined_on))) "
               "FROM roster_memberships r WHERE r.season_id=s.id)")


def downgrade():
    op.drop_column("seasons", "roster_observed_on")
