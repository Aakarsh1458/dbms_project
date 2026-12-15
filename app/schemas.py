from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)


class TeamOut(Record):
    id: int
    name: str
    city: str
    abbreviation: str
    conference: str | None
    division: str | None
    logo_url: str


class PlayerFields(Record):
    name: str = Field(min_length=1, max_length=100)
    position: str | None = Field(default=None, max_length=20)
    height_inches: int | None = Field(default=None, gt=0)
    weight_lbs: int | None = Field(default=None, gt=0)
    birth_date: date | None = None
    country: str | None = Field(default=None, max_length=80)
    draft_year: int | None = Field(default=None, ge=1946)
    draft_round: int | None = Field(default=None, ge=1)
    draft_number: int | None = Field(default=None, ge=1)


class PlayerIn(PlayerFields):
    id: int = Field(gt=0)


class PlayerPatch(PlayerFields):
    name: str | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_name(self):
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("name cannot be null")
        return self


class PlayerOut(PlayerIn):
    headshot_url: str


class SeasonOut(Record):
    id: int
    roster_observed_on: date | None
    label: str
    salary_cap: Decimal | None
    luxury_tax: Decimal | None
    first_apron: Decimal | None
    second_apron: Decimal | None
    source: str | None
    retrieved_on: date | None


class RosterOut(Record):
    season_id: int
    team_id: int
    player_id: int
    name: str
    position: str | None
    jersey: str | None
    headshot_url: str
    salary: Decimal | None


class ContractSalaryIn(Record):
    season_id: int = Field(ge=1946)
    salary: Decimal = Field(ge=0, max_digits=15, decimal_places=2)


class ContractDates(Record):
    signing_team_id: int = Field(gt=0)
    start_date: date
    end_date: date
    source: str = Field(min_length=1, max_length=255)
    retrieved_on: date
    free_agency_type: Literal["UFA", "RFA"] | None = None


class ContractIn(ContractDates):
    player_id: int = Field(gt=0)
    salaries: list[ContractSalaryIn] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_agreement(self):
        if self.end_date < self.start_date:
            raise ValueError("Contract end precedes start")
        if len({item.season_id for item in self.salaries}) != len(self.salaries):
            raise ValueError("Enter at most one salary per season")
        return self


class ContractPatch(Record):
    end_date: date | None = None
    source: str | None = Field(default=None, min_length=1, max_length=255)
    retrieved_on: date | None = None
    free_agency_type: Literal["UFA", "RFA"] | None = None
    salaries: list[ContractSalaryIn] | None = Field(default=None, max_length=20)

    @model_validator(mode="after")
    def validate_nulls(self):
        for field in self.model_fields_set - {"free_agency_type"}:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class ContractOut(ContractIn):
    id: int


class PickOut(Record):
    id: int
    draft_year: int
    round_no: int
    original_team_id: int
    real_team_id: int
    current_team_id: int
    source: str
    retrieved_on: date


class Move(Record):
    asset_id: int = Field(gt=0)
    from_team_id: int = Field(gt=0)
    to_team_id: int = Field(gt=0)


class TradeIn(Record):
    season_id: int = Field(ge=1946)
    players: list[Move] = Field(default_factory=list, max_length=30)
    picks: list[Move] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def validate_assets(self):
        if not (self.players or self.picks):
            raise ValueError("Select at least one asset")
        for group in (self.players, self.picks):
            if len({move.asset_id for move in group}) != len(group):
                raise ValueError("An asset can only move once per trade")
            if any(move.from_team_id == move.to_team_id for move in group):
                raise ValueError("Sending and receiving teams must differ")
        return self


class TradeRow(Record):
    id: int
    season_id: int
    status: Literal["proposed", "completed", "cancelled"]
    created_at: datetime
    executed_at: datetime | None


class TradePlayerAsset(Move):
    name: str
    headshot_url: str


class TradePreviewPlayer(TradePlayerAsset):
    salary: Decimal | None


class TradeDetail(TradeRow):
    teams: list[TeamOut]
    players: list[TradePlayerAsset]
    picks: list[Move]


class TradeTeamPreview(Record):
    team: TeamOut
    current_roster: int
    projected_roster: int
    incoming_known_salary: Decimal
    outgoing_known_salary: Decimal
    current_payroll: Decimal | None
    projected_payroll: Decimal | None
    current_cap_space: Decimal | None
    projected_cap_space: Decimal | None


class TradePreview(Record):
    valid: bool
    ownership_valid: bool
    salary_data_complete: bool
    missing_salary_player_ids: list[int]
    known_salary_delta: dict[int, Decimal]
    teams: list[TradeTeamPreview]
    players: list[TradePreviewPlayer]
    picks: list[Move]
    violations: list[str]
    warnings: list[str]
    note: str


class LegacyExecution(TradePreview):
    trade_id: int
