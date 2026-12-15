from functools import lru_cache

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
    with Session(engine()) as session:
        yield session
