"""Export the current SQLAlchemy schema using the MySQL dialect."""
from pathlib import Path

from sqlalchemy.dialects.mysql import dialect
from sqlalchemy.schema import CreateIndex, CreateTable

from app.models import Base


def schema_sql():
    statements = []
    mysql = dialect()
    for table in Base.metadata.sorted_tables:
        statements.append(str(CreateTable(table).compile(dialect=mysql)).strip())
        for index in sorted(table.indexes, key=lambda item: item.name):
            statements.append(str(CreateIndex(index).compile(dialect=mysql)))
    ddl = ";\n\n".join(statements) + ";\n"
    return "\n".join(line.rstrip() for line in ddl.splitlines()) + "\n"


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
    path.write_text(schema_sql(), encoding="utf-8")
