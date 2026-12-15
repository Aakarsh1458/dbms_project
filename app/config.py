from decimal import Decimal
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "mysql+pymysql://nba_app:replace_me@127.0.0.1:3306/nba_front_office"
    test_database_url: str | None = None
    nba_season: str = Field(default="2026-27", pattern=r"^\d{4}-\d{2}$")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    trade_max_roster: int = Field(default=18, ge=1)
    trade_max_salary_ratio: Decimal = Field(default=Decimal("1.25"), ge=0)
    trade_salary_buffer: Decimal = Field(default=Decimal("250000"), ge=0)
    trade_require_salaries: bool = False


@lru_cache
def settings() -> Settings:
    return Settings()
