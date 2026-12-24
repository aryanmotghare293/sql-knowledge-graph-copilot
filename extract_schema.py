"""Backward-compatible entry point for refreshing database_schema.md."""
from metadata.schema_inspector import create_database_engine, inspect_database, write_schema_markdown, OUTPUT_DIR


def main():
    engine = create_database_engine()
    try:
        catalog = inspect_database(engine)
        write_schema_markdown(catalog, OUTPUT_DIR / "database_schema.md")
        print("database_schema.md generated successfully.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
