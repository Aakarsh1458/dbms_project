from functools import lru_cache

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.config import settings


def mysql_url(value: str):
    url = make_url(value)
    if url.drivername != "mysql+pymysql" or not url.database:
        raise ValueError("Set a mysql+pymysql URL with a dedicated database name")
    return url


@lru_cache
def engine():
    return create_engine(mysql_url(settings().database_url), pool_pre_ping=True)


def db():
    try:
        source = engine()
    except (ImportError, ValueError) as exc:
        raise HTTPException(503, "MySQL configuration or driver is unavailable") from exc
    with Session(source) as session:
        yield session
