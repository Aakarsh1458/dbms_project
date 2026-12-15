from pathlib import Path

from app.models import Base
from scripts.export_schema import schema_sql

ROOT = Path(__file__).resolve().parents[1]


def test_current_mysql_ddl_matches_orm():
    expected = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    assert schema_sql() == expected
    assert len(Base.metadata.tables) == 15
    assert all(table.primary_key.columns for table in Base.metadata.tables.values())


def test_view_snapshot_matches_published_sql():
    snapshot = ROOT / "migrations" / "sql" / "0001_initial" / "views.sql"
    latest = ROOT / "migrations" / "sql" / "0003_divisions" / "team_profiles.sql"
    expected = snapshot.read_text(encoding="utf-8") + "\n" + latest.read_text(encoding="utf-8")
    assert expected == (ROOT / "sql" / "views.sql").read_text(encoding="utf-8")
