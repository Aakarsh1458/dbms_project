from pathlib import Path
from app.db import engine
with engine().begin() as conn:
    for statement in Path('sql/schema.sql').read_text().split(';'):
        if statement.strip(): conn.exec_driver_sql(statement)
