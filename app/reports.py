from typing import Annotated

from fastapi import APIRouter, Depends

from app.core_api import DB, Limit, Offset, PAGE, season_id
from app.queries import one, rows
from app.responses import ContractExpiry, PaidPlayer, Payroll, RosterComposition, SalarySummary, TradeReport
from app.trades import trade_media

router = APIRouter(prefix="/reports", tags=["Reports"])
Season = Annotated[int, Depends(season_id)]


@router.get("/payroll", response_model=list[Payroll])
@router.get("/cap-space", response_model=list[Payroll])
def payroll(s: DB, season: Season):
    return rows(s, "SELECT * FROM team_cap_position WHERE season_id=:season "
                "ORDER BY known_payroll DESC,team_id", season=season)


@router.get("/positions", response_model=list[RosterComposition], deprecated=True)
@router.get("/roster-composition", response_model=list[RosterComposition])
def positions(s: DB, season: Season):
    return rows(s, "SELECT t.id AS team_id,t.name,a.position,COUNT(*) AS player_count FROM active_roster a "
                "JOIN teams t ON t.id=a.team_id WHERE a.season_id=:season "
                "GROUP BY t.id,t.name,a.position ORDER BY t.name,a.position", season=season)


@router.get("/salaries", response_model=SalarySummary)
def salaries(s: DB, season: Season):
    return one(s, "SELECT COUNT(salary) AS known_count, SUM(salary) AS total, AVG(salary) AS average,"
               "MIN(salary) AS minimum, MAX(salary) AS maximum FROM roster_salaries WHERE season_id=:season", season=season)


@router.get("/above-average", response_model=list[PaidPlayer], deprecated=True)
@router.get("/above-average-salaries", response_model=list[PaidPlayer])
def above_average(s: DB, season: Season, limit: Limit = 50, offset: Offset = 0):
    return rows(s, "SELECT a.player_id,a.team_id,a.name,a.headshot_url,r.salary FROM roster_salaries r "
                "JOIN active_roster a USING(season_id,team_id,player_id) WHERE r.season_id=:season "
                "AND r.salary>(SELECT AVG(salary) FROM roster_salaries WHERE season_id=:season) "
                "ORDER BY r.salary DESC,a.player_id" + PAGE, season=season, limit=limit, offset=offset)


@router.get("/trade-history", response_model=list[TradeReport])
def trade_history(s: DB, season: Season, limit: Limit = 50, offset: Offset = 0):
    trades = rows(s, "SELECT t.*, (SELECT COUNT(*) FROM trade_players p WHERE p.trade_id=t.id) AS player_count, "
                "(SELECT COUNT(*) FROM trade_picks d WHERE d.trade_id=t.id) AS pick_count "
                "FROM trades t WHERE t.season_id=:season AND t.status='completed' "
                "ORDER BY t.id DESC" + PAGE, season=season, limit=limit, offset=offset)
    return [trade_media(s, trade) for trade in trades]


@router.get("/contract-expiry", response_model=list[ContractExpiry])
def contract_expiry(s: DB, season: Season):
    return rows(s, "SELECT c.id,c.name,c.player_id,c.end_date,c.free_agency_type,ll.label FROM expiring_contracts c "
                "JOIN seasons ll ON ll.id=:season WHERE c.end_date < MAKEDATE(ll.id+1,1)+INTERVAL 6 MONTH "
                "ORDER BY c.end_date,c.id", season=season)
