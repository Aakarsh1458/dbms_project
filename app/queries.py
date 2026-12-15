from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


def rows(session, sql, **params):
    return [dict(row) for row in session.execute(text(sql), params).mappings()]


def one(session, sql, **params):
    result = session.execute(text(sql), params).mappings().first()
    if result is None:
        raise HTTPException(404, "Record not found")
    return dict(result)


def run(session, sql, **params):
    return session.execute(text(sql), params)


def commit(session):
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(409, "Record conflicts with a constraint or has dependent records") from exc


def team_media(row):
    return {**row, "logo_url": f"https://cdn.nba.com/logos/nba/{row['id']}/global/L/logo.svg"}


def player_media(row):
    return {**row, "headshot_url": f"https://cdn.nba.com/headshots/nba/latest/1040x760/{row['id']}.png"}
