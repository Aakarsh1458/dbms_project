from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from app import core_api, reports, trades
from app.config import settings
from app.db import engine

app = FastAPI(title="NBA Front Office", version="0.2.0", description="Local roster, payroll and classroom trade simulator.")
app.add_middleware(
    CORSMiddleware, allow_origins=settings().cors_origins, allow_methods=["*"], allow_headers=["*"]
)

for router in (core_api.router, reports.router, trades.router):
    app.include_router(router, prefix="/api/v1")


@app.exception_handler(OperationalError)
def database_unavailable(_request, _exc):
    return JSONResponse(status_code=503, content={"detail": "MySQL is temporarily unavailable"})


@app.get("/health", tags=["System"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["System"], responses={503: {"description": "Database or schema unavailable"}})
def ready() -> dict[str, str]:
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT 1 FROM team_cap_position LIMIT 1"))
            connection.execute(text("SELECT 1 FROM team_profiles LIMIT 1"))
    except (SQLAlchemyError, ImportError, ValueError) as exc:
        raise HTTPException(503, "MySQL or the project schema is unavailable") from exc
    return {"status": "ready"}
