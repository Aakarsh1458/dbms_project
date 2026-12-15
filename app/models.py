from sqlalchemy import (
    BigInteger, CheckConstraint, Column, Computed, Date, ForeignKey,
    ForeignKeyConstraint, Index, Integer, Numeric, String, TIMESTAMP,
    UniqueConstraint, text,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Division(Base):
    __tablename__ = "divisions"
    name = Column(String(20), primary_key=True)
    conference = Column(String(8), nullable=False)
    __table_args__ = (CheckConstraint("conference IN ('East','West')", name="ck_division_conference"),)


class Team(Base):
    __tablename__ = "teams"
    id = Column(BigInteger, primary_key=True, autoincrement=False)
    name = Column(String(100), nullable=False)
    abbreviation = Column(String(4), nullable=False, unique=True)
    city = Column(String(80), nullable=False)
    division = Column(ForeignKey("divisions.name", name="fk_team_division"))


class Player(Base):
    __tablename__ = "players"
    id = Column(BigInteger, primary_key=True, autoincrement=False)
    name = Column(String(100), nullable=False, index=True)
    position = Column(String(20))
    height_inches = Column(Integer)
    weight_lbs = Column(Integer)
    birth_date = Column(Date)
    country = Column(String(80))
    draft_year = Column(Integer)
    draft_round = Column(Integer)
    draft_number = Column(Integer)


class Season(Base):
    __tablename__ = "seasons"
    id = Column(Integer, primary_key=True, autoincrement=False)
    label = Column(String(10), nullable=False, unique=True)
    salary_cap = Column(Numeric(15, 2))
    luxury_tax = Column(Numeric(15, 2))
    first_apron = Column(Numeric(15, 2))
    second_apron = Column(Numeric(15, 2))
    roster_observed_on = Column(Date)
    source = Column(String(255))
    retrieved_on = Column(Date)
    __table_args__ = (
        CheckConstraint("salary_cap >= 0", name="ck_season_cap"),
        CheckConstraint("luxury_tax >= salary_cap AND first_apron >= luxury_tax "
                        "AND second_apron >= first_apron", name="ck_season_thresholds"),
    )


class Contract(Base):
    __tablename__ = "contracts"
    id = Column(BigInteger, primary_key=True)
    player_id = Column(ForeignKey("players.id"), nullable=False)
    signing_team_id = Column(ForeignKey("teams.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False, index=True)
    free_agency_type = Column(String(12))
    source = Column(String(255), nullable=False)
    retrieved_on = Column(Date, nullable=False)
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_contract_dates"),
        CheckConstraint("free_agency_type IN ('UFA','RFA')", name="ck_contract_fa"),
        UniqueConstraint("player_id", "signing_team_id", "start_date", "end_date", name="uq_contract"),
    )


class ContractSalary(Base):
    __tablename__ = "contract_salaries"
    contract_id = Column(ForeignKey("contracts.id", ondelete="CASCADE"), primary_key=True)
    season_id = Column(ForeignKey("seasons.id"), primary_key=True)
    salary = Column(Numeric(15, 2), CheckConstraint("salary >= 0", name="ck_salary_amount"), nullable=False)


class RosterMembership(Base):
    __tablename__ = "roster_memberships"
    id = Column(BigInteger, primary_key=True)
    player_id = Column(ForeignKey("players.id"), nullable=False)
    team_id = Column(ForeignKey("teams.id"), nullable=False)
    season_id = Column(ForeignKey("seasons.id"), nullable=False)
    joined_on = Column(Date, nullable=False)
    left_on = Column(Date)
    jersey = Column(String(5))
    active_player = Column(BigInteger, Computed("CASE WHEN left_on IS NULL THEN player_id ELSE NULL END", persisted=True))
    __table_args__ = (
        UniqueConstraint("active_player", "season_id", name="uq_roster_active"),
        CheckConstraint("left_on IS NULL OR left_on >= joined_on", name="ck_roster_dates"),
        Index("ix_roster_team_season", "team_id", "season_id", "left_on"),
    )


class PlayerStatistics(Base):
    __tablename__ = "player_statistics"
    player_id = Column(ForeignKey("players.id"), primary_key=True)
    season_id = Column(ForeignKey("seasons.id"), primary_key=True)
    games = Column(Integer, nullable=False)
    points = Column(Integer, nullable=False)
    rebounds = Column(Integer, nullable=False)
    assists = Column(Integer, nullable=False)
    __table_args__ = (CheckConstraint("games >= 0 AND points >= 0 AND rebounds >= 0 AND assists >= 0", name="ck_stats_counts"),)


class Trade(Base):
    __tablename__ = "trades"
    id = Column(BigInteger, primary_key=True)
    season_id = Column(ForeignKey("seasons.id"), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    executed_at = Column(TIMESTAMP, nullable=True)
    status = Column(String(20), nullable=False, server_default="proposed")
    __table_args__ = (CheckConstraint("status IN ('proposed','completed','cancelled')", name="ck_trade_status"),)


class TradeTeam(Base):
    __tablename__ = "trade_teams"
    trade_id = Column(ForeignKey("trades.id"), primary_key=True)
    team_id = Column(ForeignKey("teams.id"), primary_key=True)


class TradePlayer(Base):
    __tablename__ = "trade_players"
    trade_id = Column(BigInteger, primary_key=True, autoincrement=False)
    player_id = Column(ForeignKey("players.id"), primary_key=True)
    from_team_id = Column(BigInteger, nullable=False)
    to_team_id = Column(BigInteger, nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["trade_id", "from_team_id"], ["trade_teams.trade_id", "trade_teams.team_id"]),
        ForeignKeyConstraint(["trade_id", "to_team_id"], ["trade_teams.trade_id", "trade_teams.team_id"]),
        CheckConstraint("from_team_id <> to_team_id", name="ck_player_trade_teams"),
    )


class DraftPick(Base):
    __tablename__ = "draft_picks"
    id = Column(BigInteger, primary_key=True)
    draft_year = Column(Integer, nullable=False)
    round_no = Column(Integer, CheckConstraint("round_no IN (1,2)", name="ck_pick_round"), nullable=False)
    original_team_id = Column(ForeignKey("teams.id"), nullable=False)
    current_team_id = Column(ForeignKey("teams.id"), nullable=False)
    source = Column(String(255), nullable=False)
    retrieved_on = Column(Date, nullable=False)
    __table_args__ = (UniqueConstraint("draft_year", "round_no", "original_team_id", name="uq_original_pick"),)


class TradePick(Base):
    __tablename__ = "trade_picks"
    trade_id = Column(BigInteger, primary_key=True, autoincrement=False)
    pick_id = Column(ForeignKey("draft_picks.id"), primary_key=True)
    from_team_id = Column(BigInteger, nullable=False)
    to_team_id = Column(BigInteger, nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(["trade_id", "from_team_id"], ["trade_teams.trade_id", "trade_teams.team_id"]),
        ForeignKeyConstraint(["trade_id", "to_team_id"], ["trade_teams.trade_id", "trade_teams.team_id"]),
        CheckConstraint("from_team_id <> to_team_id", name="ck_pick_trade_teams"),
    )


class SimulatedRoster(Base):
    __tablename__ = "simulated_roster"
    player_id = Column(ForeignKey("players.id"), primary_key=True)
    season_id = Column(ForeignKey("seasons.id"), primary_key=True)
    team_id = Column(ForeignKey("teams.id"), nullable=False)
    trade_id = Column(ForeignKey("trades.id"), nullable=False)


class SimulatedPick(Base):
    __tablename__ = "simulated_picks"
    pick_id = Column(ForeignKey("draft_picks.id"), primary_key=True)
    team_id = Column(ForeignKey("teams.id"), nullable=False)
    trade_id = Column(ForeignKey("trades.id"), nullable=False)
