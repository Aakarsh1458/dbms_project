"""Typed read models shared by reporting and frontend documentation."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from app.schemas import ContractOut, PlayerOut, Record, TradeDetail, TradeRow


class Payroll(Record):
    team_id: int
    season_id: int
    name: str
    roster_size: int
    known_salaries: int
    known_payroll: Decimal | None
    salary_cap: Decimal | None
    luxury_tax: Decimal | None
    first_apron: Decimal | None
    second_apron: Decimal | None
    simplified_cap_space: Decimal | None
    cap_utilization_pct: Decimal | None


class PaidPlayer(Record):
    player_id: int
    team_id: int
    name: str
    headshot_url: str
    salary: Decimal


class SalarySummary(Record):
    known_count: int
    total: Decimal | None
    average: Decimal | None
    minimum: Decimal | None
    maximum: Decimal | None


class Dashboard(Record):
    season_id: int
    team_count: int
    player_count: int
    roster_count: int
    average_salary: Decimal | None
    known_salary_count: int
    payroll: list[Payroll]
    highest_paid: list[PaidPlayer]
    recent_trades: list[TradeRow]


class RosterMembershipOut(Record):
    id: int
    team_id: int
    season_id: int
    joined_on: date
    left_on: date | None
    jersey: str | None
    team_name: str


class SimulatedMove(Record):
    trade_id: int
    season_id: int
    executed_at: datetime
    from_team_id: int
    to_team_id: int


class PlayerHistory(Record):
    real_memberships: list[RosterMembershipOut]
    simulated_moves: list[SimulatedMove]


class PlayerStatisticsOut(Record):
    player_id: int
    season_id: int
    games: int
    points: int
    rebounds: int
    assists: int


class PlayerDetail(PlayerOut):
    memberships: list[RosterMembershipOut]
    contracts: list[ContractOut]


class FreeAgent(Record):
    contract_id: int
    player_id: int
    name: str
    end_date: date
    free_agency_type: Literal["UFA", "RFA"]


class ContractExpiry(Record):
    id: int
    player_id: int
    name: str
    end_date: date
    free_agency_type: Literal["UFA", "RFA"] | None


class RosterComposition(Record):
    team_id: int
    name: str
    position: str | None
    player_count: int


class TradeReport(TradeDetail):
    player_count: int
    pick_count: int


class Saved(Record):
    id: int


class Deleted(Record):
    deleted: int
