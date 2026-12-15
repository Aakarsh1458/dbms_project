from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import db
from app.models import Contract, ContractSalary, Player
from app.queries import commit, one, player_media, rows, team_media
from app.responses import (
    ContractExpiry, Dashboard, Deleted, FreeAgent, Payroll, PlayerDetail,
    PlayerHistory, PlayerStatisticsOut, Saved,
)
from app.schemas import (
    ContractIn, ContractOut, ContractPatch, PickOut, PlayerIn, PlayerOut, PlayerPatch,
    PlayerFields, RosterOut, SeasonOut, TeamOut, TradeRow,
)

router = APIRouter()
DB = Annotated[Session, Depends(db)]
Limit = Annotated[int, Query(ge=1, le=200)]
Offset = Annotated[int, Query(ge=0)]
PAGE = " LIMIT :limit OFFSET :offset"


def season_id(season: int | None = None):
    return season if season is not None else int(settings().nba_season[:4])


def team(s, team_id):
    return team_media(one(s, "SELECT * FROM team_profiles WHERE id=:id", id=team_id))


def player(s, player_id):
    result = s.get(Player, player_id)
    if result is None:
        raise HTTPException(404, "Player not found")
    return result


def membership_history(s, player_id):
    real = rows(s, "SELECT r.id,r.team_id,r.season_id,r.joined_on,r.left_on,r.jersey,t.name AS team_name "
                "FROM roster_memberships r JOIN teams t ON t.id=r.team_id WHERE r.player_id=:id "
                "ORDER BY r.joined_on DESC,r.id DESC", id=player_id)
    simulated = rows(s, "SELECT t.id AS trade_id,t.season_id,t.executed_at,m.from_team_id,m.to_team_id "
                     "FROM trade_players m JOIN trades t ON t.id=m.trade_id WHERE m.player_id=:id "
                     "AND t.status='completed' ORDER BY t.executed_at DESC,t.id DESC", id=player_id)
    return {"real_memberships": real, "simulated_moves": simulated}


def contract_record(s, contract_id):
    item = one(s, "SELECT * FROM contracts WHERE id=:id", id=contract_id)
    item["salaries"] = rows(s, "SELECT season_id,salary FROM contract_salaries WHERE contract_id=:id ORDER BY season_id",
                            id=contract_id)
    return item


def find_contracts(s, player_id=None, team_id=None, limit=50, offset=0):
    ids = rows(s, "SELECT id FROM contracts WHERE (:player IS NULL OR player_id=:player) "
               "AND (:team IS NULL OR signing_team_id=:team) ORDER BY end_date DESC,id DESC" + PAGE,
               player=player_id, team=team_id, limit=limit, offset=offset)
    return [contract_record(s, row["id"]) for row in ids]


def assign_salaries(s, contract_id, salaries):
    season_ids = [item.season_id for item in salaries]
    if len(season_ids) != len(set(season_ids)):
        raise HTTPException(422, "Enter at most one salary per season")
    s.execute(delete(ContractSalary).where(ContractSalary.contract_id == contract_id))
    s.add_all(ContractSalary(contract_id=contract_id, **item.model_dump()) for item in salaries)


@router.get("/seasons", response_model=list[SeasonOut], tags=["League"])
def list_seasons(s: DB):
    return rows(s, "SELECT * FROM seasons ORDER BY id DESC")


@router.get("/dashboard", response_model=Dashboard, tags=["League"])
def dashboard(s: DB, season: Annotated[int, Depends(season_id)]):
    totals = one(s, "SELECT (SELECT COUNT(*) FROM teams) AS team_count,"
                 "(SELECT COUNT(*) FROM players) AS player_count,"
                 "COUNT(*) AS roster_count,AVG(salary) AS average_salary,COUNT(salary) AS known_salary_count "
                 "FROM roster_salaries WHERE season_id=:season", season=season)
    return dict(season_id=season, **totals,
                payroll=rows(s, "SELECT * FROM team_cap_position WHERE season_id=:season ORDER BY known_payroll DESC,team_id", season=season),
                highest_paid=rows(s, "SELECT a.player_id,a.team_id,a.name,a.headshot_url,r.salary FROM active_roster a "
                                  "JOIN roster_salaries r USING(season_id,team_id,player_id) WHERE a.season_id=:season "
                                  "AND r.salary IS NOT NULL ORDER BY r.salary DESC,a.player_id LIMIT 10", season=season),
                recent_trades=rows(s, "SELECT * FROM trades WHERE season_id=:season AND status='completed' ORDER BY id DESC LIMIT 10",
                                  season=season))


@router.get("/teams", response_model=list[TeamOut], tags=["Teams"])
def list_teams(s: DB, conference: str | None = None, division: str | None = None,
               search: str = "", limit: Limit = 50, offset: Offset = 0):
    teams = rows(s, "SELECT * FROM team_profiles WHERE (:conf IS NULL OR conference=:conf) "
                 "AND (:div IS NULL OR division=:div) AND (name LIKE :q OR abbreviation LIKE :q) "
                 "ORDER BY name,id" + PAGE, conf=conference, div=division, q=f"%{search}%", limit=limit, offset=offset)
    return [team_media(row) for row in teams]


@router.get("/teams/{team_id}", response_model=TeamOut, tags=["Teams"])
def get_team(team_id: int, s: DB):
    return team(s, team_id)


@router.get("/teams/{team_id}/roster", response_model=list[RosterOut], tags=["Teams"])
def team_roster(team_id: int, s: DB, season: Annotated[int, Depends(season_id)]):
    team(s, team_id)
    return rows(s, "SELECT a.*,r.salary FROM active_roster a JOIN roster_salaries r USING(season_id,team_id,player_id) "
                "WHERE a.team_id=:id AND a.season_id=:season ORDER BY a.name,a.player_id", id=team_id, season=season)


@router.get("/teams/{team_id}/payroll", response_model=Payroll, tags=["Teams"])
def team_payroll(team_id: int, s: DB, season: Annotated[int, Depends(season_id)]):
    return one(s, "SELECT * FROM team_cap_position WHERE team_id=:id AND season_id=:season", id=team_id, season=season)


@router.get("/teams/{team_id}/contracts", response_model=list[ContractOut], tags=["Teams"])
def team_contracts(team_id: int, s: DB, limit: Limit = 50, offset: Offset = 0):
    team(s, team_id)
    return find_contracts(s, team_id=team_id, limit=limit, offset=offset)


@router.get("/teams/{team_id}/draft-picks", response_model=list[PickOut], tags=["Teams"])
def team_picks(team_id: int, s: DB, limit: Limit = 50, offset: Offset = 0):
    team(s, team_id)
    return list_picks(s=s, team_id=team_id, limit=limit, offset=offset)


@router.get("/teams/{team_id}/trades", response_model=list[TradeRow], tags=["Teams"])
def team_trades(team_id: int, s: DB, limit: Limit = 50, offset: Offset = 0):
    team(s, team_id)
    return rows(s, "SELECT t.* FROM trades t JOIN trade_teams x ON x.trade_id=t.id WHERE x.team_id=:id "
                "ORDER BY t.id DESC" + PAGE, id=team_id, limit=limit, offset=offset)


@router.get("/players", response_model=list[PlayerOut], tags=["Players"])
def list_players(s: DB, search: Annotated[str, Query(max_length=100)] = "", position: str | None = None,
                 sort: Literal["name", "-name", "id"] = "name", limit: Limit = 50, offset: Offset = 0):
    order_by = {"name": "name,id", "-name": "name DESC,id", "id": "id"}[sort]
    result = rows(s, "SELECT * FROM players WHERE name LIKE :q AND (:position IS NULL OR position=:position) "
                  f"ORDER BY {order_by}" + PAGE, q=f"%{search}%", position=position, limit=limit, offset=offset)
    return [player_media(row) for row in result]


@router.get("/players/{player_id}", response_model=PlayerDetail, tags=["Players"])
def get_player(player_id: int, s: DB):
    item = player_media({"id": player_id, **PlayerFields.model_validate(player(s, player_id)).model_dump()})
    item["memberships"] = membership_history(s, player_id)["real_memberships"]
    item["contracts"] = find_contracts(s, player_id=player_id)
    return item


@router.get("/players/{player_id}/contracts", response_model=list[ContractOut], tags=["Players"])
def player_contracts(player_id: int, s: DB, limit: Limit = 50, offset: Offset = 0):
    player(s, player_id)
    return find_contracts(s, player_id=player_id, limit=limit, offset=offset)


@router.get("/players/{player_id}/history", response_model=PlayerHistory, tags=["Players"])
def player_history(player_id: int, s: DB):
    player(s, player_id)
    return membership_history(s, player_id)


@router.get("/players/{player_id}/statistics", response_model=list[PlayerStatisticsOut], tags=["Players"])
def player_stats(player_id: int, s: DB):
    player(s, player_id)
    return rows(s, "SELECT * FROM player_statistics WHERE player_id=:id ORDER BY season_id DESC", id=player_id)


@router.post("/players", status_code=201, response_model=Saved, tags=["Players"])
def create_player(data: PlayerIn, s: DB):
    s.add(Player(**data.model_dump()))
    commit(s)
    return {"id": data.id}


@router.put("/players/{player_id}", deprecated=True, response_model=Saved, tags=["Players"])
def put_player(player_id: int, data: PlayerFields, s: DB):
    record = player(s, player_id)
    for key, value in data.model_dump().items():
        setattr(record, key, value)
    commit(s)
    return {"id": player_id}


@router.patch("/players/{player_id}", response_model=Saved, tags=["Players"])
def patch_player(player_id: int, data: PlayerPatch, s: DB):
    record = player(s, player_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(record, key, value)
    commit(s)
    return {"id": player_id}


@router.delete("/players/{player_id}", response_model=Deleted, tags=["Players"])
def delete_player(player_id: int, s: DB):
    s.delete(player(s, player_id))
    commit(s)
    return {"deleted": player_id}


@router.get("/contracts", response_model=list[ContractOut], tags=["Contracts"])
def list_contracts(s: DB, player_id: int | None = None, team_id: int | None = None,
                   limit: Limit = 50, offset: Offset = 0):
    return find_contracts(s, player_id=player_id, team_id=team_id, limit=limit, offset=offset)


@router.get("/contracts/expiring", response_model=list[ContractExpiry], tags=["Free agency"])
def expiring(s: DB, through: date | None = None, limit: Limit = 50, offset: Offset = 0):
    return rows(s, "SELECT * FROM expiring_contracts WHERE (:through IS NULL OR end_date<=:through) "
                "ORDER BY end_date,id" + PAGE, through=through, limit=limit, offset=offset)


@router.get("/contracts/{contract_id}", response_model=ContractOut, tags=["Contracts"])
def get_contract(contract_id: int, s: DB):
    return contract_record(s, contract_id)


@router.post("/contracts", status_code=201, response_model=ContractOut, tags=["Contracts"])
def create_contract(data: ContractIn, s: DB):
    c = Contract(**data.model_dump(exclude={"salaries"}))
    s.add(c)
    try:
        s.flush()
    except IntegrityError as exc:
        s.rollback()
        raise HTTPException(409, "Contract conflicts with a constraint or references an unknown player or team") from exc
    cid = c.id
    assign_salaries(s, cid, data.salaries)
    commit(s)
    return contract_record(s, cid)


@router.patch("/contracts/{contract_id}", response_model=ContractOut, tags=["Contracts"])
def patch_contract(contract_id: int, data: ContractPatch, s: DB):
    c = s.scalar(select(Contract).where(Contract.id == contract_id).with_for_update())
    if c is None:
        raise HTTPException(404, "Contract not found")
    changes = data.model_dump(exclude_unset=True, exclude={"salaries"})
    if changes.get("end_date", c.end_date) < c.start_date:
        raise HTTPException(422, "Contract end precedes start")
    for key, value in changes.items():
        setattr(c, key, value)
    if data.salaries is not None:
        assign_salaries(s, contract_id, data.salaries)
    commit(s)
    return contract_record(s, contract_id)


@router.delete("/contracts/{contract_id}", response_model=Deleted, tags=["Contracts"])
def delete_contract(contract_id: int, s: DB):
    c = s.get(Contract, contract_id)
    if c is None:
        raise HTTPException(404, "Contract not found")
    s.delete(c)
    commit(s)
    return {"deleted": contract_id}


@router.get("/draft-picks", response_model=list[PickOut], tags=["Draft assets"])
def list_picks(s: DB, team_id: int | None = None, draft_year: int | None = None,
               limit: Limit = 50, offset: Offset = 0):
    return rows(s, "SELECT * FROM draft_asset_ownership WHERE (:team IS NULL OR current_team_id=:team) "
                "AND (:year IS NULL OR draft_year=:year) ORDER BY draft_year,round_no,id" + PAGE,
                team=team_id, year=draft_year, limit=limit, offset=offset)


@router.get("/draft-picks/{pick_id}", response_model=PickOut, tags=["Draft assets"])
def get_pick(pick_id: int, s: DB):
    return one(s, "SELECT * FROM draft_asset_ownership WHERE id=:id", id=pick_id)


@router.get("/free-agents", response_model=list[FreeAgent], tags=["Free agency"])
def free_agents(s: DB, season: Annotated[int, Depends(season_id)],
                limit: Limit = 50, offset: Offset = 0):
    return rows(s, "SELECT c.id AS contract_id,c.player_id,p.name,c.end_date,c.free_agency_type "
                "FROM contracts c JOIN players p ON p.id=c.player_id JOIN seasons s ON s.id=:season "     "WHERE s.roster_observed_on IS NOT NULL AND c.end_date<CURRENT_DATE "
                "AND c.free_agency_type IS NOT NULL AND NOT EXISTS "
                "(SELECT 1 FROM real_active_roster r WHERE r.season_id=:season AND r.player_id=c.player_id) "
                "AND NOT EXISTS (SELECT 1 FROM contracts n WHERE n.player_id=c.player_id "
                "AND (n.end_date>c.end_date OR (n.end_date=c.end_date AND n.id>c.id))) "
                "ORDER BY c.end_date DESC,c.id" + PAGE, season=season, limit=limit, offset=offset)


@router.get("/free-agents/upcoming", response_model=list[ContractExpiry], tags=["Free agency"])
def upcoming(s: DB, through: date | None = None, limit: Limit = 50, offset: Offset = 0):
    return rows(s, "SELECT * FROM expiring_contracts WHERE free_agency_type IS NOT NULL "
                "AND (:through IS NULL OR end_date<=:through) ORDER BY end_date,id" + PAGE,
                through=through, limit=limit, offset=offset)
