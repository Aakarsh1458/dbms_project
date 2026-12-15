"""Apply migrations to the configured dedicated MySQL database."""
from pathlib import Path

from alembic import command
from alembic.config import Config


def run():
    ini = Path(__file__).resolve().parents[1] / "alembic.ini"
    command.upgrade(Config(str(ini)), "head")


if __name__ == "__main__":
    run()
