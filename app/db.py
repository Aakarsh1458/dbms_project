import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
load_dotenv()
URL = os.getenv('DATABASE_URL', 'mysql+pymysql://nba:change_me@127.0.0.1:3306/nba_front_office')
# Lazy initialization permits OpenAPI generation without a database driver.
_engine = None
def engine():
    global _engine
    if _engine is None:
        _engine = create_engine(URL, pool_pre_ping=True)
    return _engine

def db():
    with sessionmaker(bind=engine())() as session:
        yield session
