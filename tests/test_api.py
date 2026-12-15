from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.db import db, mysql_url
from app.main import app
from app.schemas import ContractIn, TradeIn
from app.trades import calc_preview
from scripts.import_nba import birth_date, inches

client = TestClient(app)


@pytest.fixture
def validation_client():
    app.dependency_overrides[db] = lambda: None
    try:
        yield client
    finally:
        app.dependency_overrides.clear()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_ready_returns_503_without_database(monkeypatch):
    def missing():
        raise ImportError("Missing driver")

    monkeypatch.setattr("app.main.engine", missing)
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == "MySQL or the project schema is unavailable"


def test_openapi():
    paths = client.get("/openapi.json").json()["paths"]
    assert "post" in paths["/api/v1/trades/{trade_id}/execute"]
    assert "patch" in paths["/api/v1/contracts/{contract_id}"]
    assert "get" in paths["/api/v1/players/{player_id}/history"]


@pytest.mark.parametrize("moves", [
    [],
    [{"asset_id": 0, "from_team_id": 1, "to_team_id": 2}],
    [{"asset_id": 1, "from_team_id": 1, "to_team_id": 1}],
    [{"asset_id": 1, "from_team_id": 1, "to_team_id": 2},
     {"asset_id": 1, "from_team_id": 2, "to_team_id": 3}],
])
def test_trade_rejects_invalid_payload(validation_client, moves):
    response = validation_client.post("/api/v1/trades/preview", json={"season_id": 2026, "players": moves})
    assert response.status_code == 422


@pytest.mark.parametrize("query", ["offset=-1", "limit=201", "sort=payroll"])
def test_players_rejects_invalid_query(validation_client, query):
    assert validation_client.get(f"/api/v1/players?{query}").status_code == 422


def test_contract_does_not_accept_negative_salary_or_invalid_dates():
    data = dict(player_id=1, signing_team_id=2, start_date="2026-07-01", end_date="2027-06-30",
                source="https://example.test", retrieved_on="2026-12-15",
                salaries=[{"season_id": 2026, "salary": "-0.01"}])
    with pytest.raises(ValidationError):
        ContractIn(**data)
    with pytest.raises(ValidationError):
        ContractIn(**{**data, "salaries": [], "end_date": "2026-06-30"})


def test_ingest_converts_upstream_height_and_dates():
    assert inches("6-10") == 82
    assert inches("N/A") is None
    assert birth_date("Dec 30, 1984") == date(1984, 12, 30)
    assert birth_date("1984-12-30T00:00:00") == date(1984, 12, 30)


def test_rejects_non_mysql_database():
    with pytest.raises(ValueError):
        mysql_url("sqlite:///:memory:")


def preview_reads(monkeypatch, salary, incoming=Decimal("2000000")):
    def one(_session, sql, **params):
        if "FROM seasons" in sql:
            return {"salary_cap": Decimal("1000000")}
        if "FROM team_profiles" in sql or "FROM players" in sql:
            return {"id": params["id"], "name": "Synthetic record"}
        if "FROM team_cap_position" in sql:
            if params["team"] == 1 and salary is None:
                return {"roster_size": 2, "known_salaries": 1, "known_payroll": Decimal("700000")}
            return {"roster_size": 2, "known_salaries": 2, "known_payroll": incoming}
        raise AssertionError(sql)

    def rows(_session, sql, **params):
        assert "FROM roster_salaries" in sql
        return [{"team_id": 1, "salary": salary}]

    monkeypatch.setattr("app.trades.one", one)
    monkeypatch.setattr("app.trades.rows", rows)


def single_move():
    return TradeIn(season_id=2026, players=[{"asset_id": 1, "from_team_id": 1, "to_team_id": 2}])


def test_preview_projects_exact_known_payroll(monkeypatch):
    preview_reads(monkeypatch, Decimal("200000"))
    result = calc_preview(None, single_move())
    assert result["valid"]
    assert result["known_salary_delta"] == {1: Decimal("-200000"), 2: Decimal("200000")}
    assert result["teams"][1]["projected_roster"] == 3
    assert result["teams"][1]["projected_payroll"] == Decimal("2200000")


def test_preview_applies_simplified_matching(monkeypatch):
    preview_reads(monkeypatch, Decimal("500000"))
    result = calc_preview(None, single_move())
    assert not result["valid"]
    assert result["ownership_valid"]
    assert any("matching limit" in message for message in result["violations"])


def test_unknown_salaries_are_not_zero(monkeypatch):
    preview_reads(monkeypatch, None)
    result = calc_preview(None, single_move())
    assert result["missing_salary_player_ids"] == [1]
    assert result["teams"][0]["current_payroll"] is None
    assert result["teams"][1]["projected_payroll"] is None
    assert result["warnings"]


def test_invalid_ownership_is_reported(monkeypatch):
    preview_reads(monkeypatch, Decimal("200000"))
    monkeypatch.setattr("app.trades.rows", lambda *_args, **_kwargs: [{"team_id": 2, "salary": Decimal("200000")}])
    result = calc_preview(None, single_move())
    assert not result["valid"]
    assert not result["ownership_valid"]
    assert result["teams"][0]["projected_payroll"] is None
