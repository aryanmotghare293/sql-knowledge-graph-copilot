"""Generate lightweight, configurable column-level data profiles."""
from __future__ import annotations

import json
import os
from pathlib import Path

from sqlalchemy import inspect, text
from dotenv import load_dotenv

from metadata.schema_inspector import BASE_DIR, OUTPUT_DIR, create_database_engine


def profile_database(engine, catalog: dict, include_sample_values: bool = False,
                     max_sample_values: int = 5) -> dict:
    """
    Profile null counts and distinct counts. Sample values are disabled by
    default because business databases may contain personal information.
    """
    inspector = inspect(engine)
    schema_name = catalog.get("database")
    preparer = engine.dialect.identifier_preparer
    result = {
        "database": schema_name,
        "generated_at": catalog.get("generated_at"),
        "sample_values_included": include_sample_values,
        "tables": {},
    }

    with engine.connect() as connection:
        for table_name, table_meta in catalog["tables"].items():
            qt = preparer.quote(table_name)
            table_profile = {}
            for col in table_meta["columns"]:
                column_name = col["name"]
                qc = preparer.quote(column_name)
                item = {"type": col["type"], "nullable": col["nullable"]}
                try:
                    row = connection.execute(text(
                        f"SELECT COUNT(*) AS total_rows, "
                        f"SUM(CASE WHEN {qc} IS NULL THEN 1 ELSE 0 END) AS null_count, "
                        f"COUNT(DISTINCT {qc}) AS distinct_count "
                        f"FROM {qt}"
                    )).mappings().one()
                    item.update({
                        "total_rows": int(row["total_rows"] or 0),
                        "null_count": int(row["null_count"] or 0),
                        "distinct_count": int(row["distinct_count"] or 0),
                    })
                    total = item["total_rows"]
                    item["null_percentage"] = (
                        round(item["null_count"] / total * 100, 2)
                        if total else 0.0
                    )
                    if include_sample_values:
                        values = connection.execute(text(
                            f"SELECT DISTINCT {qc} FROM {qt} "
                            f"WHERE {qc} IS NOT NULL LIMIT :sample_limit"
                        ), {"sample_limit": max_sample_values}).scalars().all()
                        item["sample_values"] = [str(v) for v in values]
                except Exception as exc:
                    item["profile_error"] = str(exc)
                table_profile[column_name] = item
            result["tables"][table_name] = table_profile
    return result


def main():
    load_dotenv(BASE_DIR / ".env")
    engine = create_database_engine()
    try:
        metadata_path = OUTPUT_DIR / "database_metadata.json"
        if not metadata_path.exists():
            raise FileNotFoundError(
                "Run `python -m metadata.schema_inspector` first."
            )
        catalog = json.loads(metadata_path.read_text(encoding="utf-8"))
        # Sample values intentionally remain disabled unless explicitly opted in.
        include_samples = os.getenv("PROFILE_INCLUDE_SAMPLE_VALUES", "false").lower() == "true"
        profile = profile_database(engine, catalog, include_sample_values=include_samples)
        output = OUTPUT_DIR / "data_profile.json"
        output.write_text(json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Data profile saved to: {output}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
