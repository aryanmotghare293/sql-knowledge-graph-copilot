"""
Inspect a connected SQL database and export a portable metadata catalog.
No table names or relationships are hardcoded.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"


def create_database_engine():
    """Create a SQLAlchemy engine from environment variables."""
    load_dotenv(BASE_DIR / ".env")
    driver = os.getenv("DB_DRIVER", "mysql+mysqlconnector")
    required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(
            "Missing database configuration: " + ", ".join(missing)
            + ". Copy .env.example to .env and fill in your own values."
        )

    url = URL.create(
        drivername=driver,
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
        query={"charset": "utf8mb4"} if driver.startswith("mysql") else {},
    )
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800)


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def inspect_database(engine, include_row_counts: bool = True) -> dict:
    """Read tables, columns, keys, indexes and foreign-key relationships."""
    inspector = inspect(engine)
    schema_name = os.getenv("DB_SCHEMA") or os.getenv("DB_NAME")
    table_names = inspector.get_table_names(schema=schema_name)
    catalog = {
        "database": schema_name,
        "dialect": engine.dialect.name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "tables": {},
        "relationships": [],
    }

    preparer = engine.dialect.identifier_preparer
    with engine.connect() as connection:
        for table_name in table_names:
            table_meta = {
                "name": table_name,
                "columns": [],
                "primary_key": inspector.get_pk_constraint(
                    table_name, schema=schema_name
                ).get("constrained_columns") or [],
                "foreign_keys": [],
                "indexes": inspector.get_indexes(table_name, schema=schema_name),
                "unique_constraints": inspector.get_unique_constraints(
                    table_name, schema=schema_name
                ),
            }

            for column in inspector.get_columns(table_name, schema=schema_name):
                table_meta["columns"].append({
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": bool(column.get("nullable", True)),
                    "default": _json_safe(column.get("default")),
                    "autoincrement": _json_safe(column.get("autoincrement")),
                    "comment": column.get("comment"),
                })

            for fk in inspector.get_foreign_keys(table_name, schema=schema_name):
                fk_record = {
                    "name": fk.get("name"),
                    "columns": fk.get("constrained_columns") or [],
                    "referred_table": fk.get("referred_table"),
                    "referred_columns": fk.get("referred_columns") or [],
                    "referred_schema": fk.get("referred_schema"),
                }
                table_meta["foreign_keys"].append(fk_record)
                catalog["relationships"].append({
                    "from_table": table_name,
                    "from_columns": fk_record["columns"],
                    "to_table": fk_record["referred_table"],
                    "to_columns": fk_record["referred_columns"],
                    "constraint_name": fk_record["name"],
                })

            if include_row_counts:
                quoted_table = preparer.quote(table_name)
                try:
                    count = connection.execute(
                        text(f"SELECT COUNT(*) FROM {quoted_table}")
                    ).scalar_one()
                    table_meta["row_count"] = int(count)
                except Exception as exc:
                    table_meta["row_count"] = None
                    table_meta["row_count_error"] = str(exc)

            catalog["tables"][table_name] = table_meta

    return catalog


def write_schema_markdown(catalog: dict, path: Path) -> None:
    """Generate the familiar schema markdown from live metadata."""
    lines = [f"# Database Schema: {catalog['database']}", ""]
    for table_name, table in sorted(catalog["tables"].items()):
        lines += [f"## Table: {table_name}", ""]
        if table.get("row_count") is not None:
            lines += [f"Rows: {table['row_count']}", ""]
        lines += [
            "| Column | Type | Nullable | Key |",
            "|---|---|---|---|",
        ]
        pk = set(table.get("primary_key", []))
        fk_cols = {
            col for fk in table.get("foreign_keys", [])
            for col in fk.get("columns", [])
        }
        for col in table["columns"]:
            key = "PRI" if col["name"] in pk else ("MUL" if col["name"] in fk_cols else "")
            lines.append(
                f"| {col['name']} | {col['type']} | "
                f"{'YES' if col['nullable'] else 'NO'} | {key} |"
            )
        lines.append("")
    lines += ["## Foreign Key Relationships", ""]
    for rel in catalog["relationships"]:
        left = ", ".join(rel["from_columns"])
        right = ", ".join(rel["to_columns"])
        lines.append(
            f"- {rel['from_table']}.{left} → "
            f"{rel['to_table']}.{right}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_database_engine()
    try:
        catalog = inspect_database(engine)
        json_path = OUTPUT_DIR / "database_metadata.json"
        json_path.write_text(
            json.dumps(catalog, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        write_schema_markdown(catalog, OUTPUT_DIR / "database_schema.md")
        print(f"Discovered {len(catalog['tables'])} tables.")
        print(f"Metadata: {json_path}")
        print(f"Schema: {OUTPUT_DIR / 'database_schema.md'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
