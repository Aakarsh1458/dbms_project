"""Integration tests against an explicitly configured, empty MySQL test schema."""
from datetime import date
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session

from app.config import settings
from app.db import db, mysql_url
from app.main import app
from scripts.import_nba import save_snapshot

ROOT = Path(__file__).resolve().parents[1]
SEASON = 2026
PLAYER = 990000001
PICK = {"asset_id": 1, "from_team_id": 2, "to_team_id": 1}
MOVE = {"asset_id": PLAYER, "from_team_id": 1, "to_team_id": 2}
TRADE = {"season_id": SEASON, "players": [MOVE], "picks": [PICK]}


@pytest.fixture(scope="module")
def mysql():
    configured = settings().test_database_url
    if not configured:
        pytest.skip("TEST_DATABASE_URL is not configured for an empty dedicated MySQL test schema")
    url = mysql_url(configured)
    primary = mysql_url(settings().database_url)
    if not url.database.endswith("_test") or (
        url.database == primary.database and url.host == primary.host and url.port == primary.port
    ):
        pytest.fail("The MySQL integration suite requires a different schema ending in _test")
    engine = create_engine(url)
    inspector = inspect(engine)
    if inspector.get_table_names() or inspector.get_view_names():
        pytest.fail("The MySQL test schema must start empty")
    cfg = Config(str(ROOT / "alembic.ini"))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(settings(), "database_url", configured)
        command.upgrade(cfg, "head")
        try:
            yield engine
        finally:
            command.downgrade(cfg, "base")
            engine.dispose()


def team(id, abbreviation):
    return {"id": id, "abbreviation": abbreviation, "name": f"Synthetic {abbreviation}", "city": "Test"}


def seed(mysql):
    teams = [team(1, "ONE"), team(2, "TWO"), team(3, "THR")]
    players = {PLAYER: {"id": PLAYER, "name": "Synthetic Guard", "position": "G"}}
    assignments = {PLAYER: (1, "00")}
    save_snapshot("2026-27", date(2026, 12, 1), teams, players, assignments, [], source_engine=mysql)
    return teams, players, assignments


@pytest.fixture
def api(mysql, monkeypatch):
    def session():
        with Session(mysql) as connection:
            yield connection

    monkeypatch.setitem(app.dependency_overrides, db, session)
    return TestClient(app)


def test_ingestion_foreign_keys_payroll_trade_rollback_and_history(mysql, api, monkeypatch):
    teams, players, assignments = seed(mysql)
    save_snapshot("2026-27", date(2026, 12, 1), teams, players, assignments, [], source_engine=mysql)
    with mysql.begin() as connection:
        assert connection.execute(text("SELECT COUNT(*) FROM roster_memberships")).scalar_one() == 1
        connection.execute(text("UPDATE seasons SET salary_cap=1000000 WHERE id=2026"))
        connection.execute(text(
            "INSERT INTO draft_picks(draft_year,round_no,original_team_id,current_team_id,source,retrieved_on) "
            "VALUES(2027,1,2,2,'Synthetic test fixture','2026-12-01')"
        ))
    response = api.post("/api/v1/contracts", json={
        "player_id": PLAYER, "signing_team_id": 1, "start_date": "2026-07-01",
        "end_date": "2027-06-30", "source": "Synthetic test fixture", "retrieved_on": "2026-12-01",
        "salaries": [{"season_id": 2026, "salary": "25000.00"}],
    })
    assert response.status_code == 201, response.text
    assert api.delete(f"/api/v1/players/{PLAYER}").status_code == 409
    assert api.get("/api/v1/draft-picks").json()[0]["current_team_id"] == 2
    assert api.get("/api/v1/teams/1/roster").json()[0]["salary"] == "25000.00"

    preview = api.post("/api/v1/trades/preview", json=TRADE)
    assert preview.status_code == 200, preview.text
    assert preview.json()["ownership_valid"]
    assert api.get("/api/v1/trades").json() == []

    proposal = api.post("/api/v1/trades", json=TRADE)
    assert proposal.status_code == 201, proposal.text
    tid = proposal.json()["id"]
    from app.trades import run as original_run

    def fail_on_pick(session, statement, **params):
        if statement.startswith("INSERT INTO simulated_picks"):
            raise HTTPException(409, "Forced test failure after writing simulated roster")
        return original_run(session, statement, **params)

    with monkeypatch.context() as fail:
        fail.setattr("app.trades.run", fail_on_pick)
        assert api.post(f"/api/v1/trades/{tid}/execute").status_code == 409
    assert api.get("/api/v1/teams/1/roster").json()[0]["player_id"] == PLAYER
    assert api.get(f"/api/v1/trades/{tid}").json()["status"] == "proposed"

    done = api.post(f"/api/v1/trades/{tid}/execute")
    assert done.status_code == 200, done.text
    assert done.json()["status"] == "completed"
    assert api.post(f"/api/v1/trades/{tid}/execute").status_code == 200
    assert api.post(f"/api/v1/trades/{tid}/cancel").status_code == 409
    assert api.post("/api/v1/trades/execute", json=TRADE).status_code == 409
    assert api.get("/api/v1/teams/1/roster").json() == []
    assert api.get("/api/v1/teams/2/roster").json()[0]["salary"] == "25000.00"
    assert api.get("/api/v1/draft-picks").json()[0]["current_team_id"] == 1

    # A later real snapshot moves the player to a third team, leaving the simulation intact.
    save_snapshot("2026-27", date(2026, 12, 2), teams, players, {PLAYER: (3, "7")}, [], source_engine=mysql)
    history = api.get(f"/api/v1/players/{PLAYER}/history").json()
    assert len(history["real_memberships"]) == 2
    assert history["real_memberships"][0]["team_id"] == 3
    assert history["simulated_moves"][0]["to_team_id"] == 2
    assert api.get("/api/v1/teams/2/roster").json()[0]["player_id"] == PLAYER
    assert api.get("/api/v1/reports/salaries").json()["known_count"] == 1
    assert api.get("/api/v1/players?search=synthetic&limit=1").json()[0]["id"] == PLAYER
    assert api.get("/api/v1/players?offset=1").json() == []
