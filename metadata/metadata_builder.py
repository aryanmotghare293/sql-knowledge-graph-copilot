"""Build the Phase 1 database intelligence artifacts."""
from __future__ import annotations

import json
from pathlib import Path

from metadata.schema_inspector import (
    OUTPUT_DIR, create_database_engine, inspect_database, write_schema_markdown
)
from metadata.data_profiler import profile_database


def build_metadata():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_database_engine()
    try:
        catalog = inspect_database(engine, include_row_counts=True)
        profile = profile_database(engine, catalog, include_sample_values=False)
        (OUTPUT_DIR / "database_metadata.json").write_text(
            json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (OUTPUT_DIR / "data_profile.json").write_text(
            json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        write_schema_markdown(catalog, OUTPUT_DIR / "database_schema.md")
        print("Phase 1 metadata artifacts generated:")
        for filename in ("database_metadata.json", "data_profile.json", "database_schema.md"):
            print(f" - {OUTPUT_DIR / filename}")
        print(f"Tables discovered: {len(catalog['tables'])}")
        print(f"Foreign-key relationships discovered: {len(catalog['relationships'])}")
        return catalog, profile
    finally:
        engine.dispose()


if __name__ == "__main__":
    build_metadata()
