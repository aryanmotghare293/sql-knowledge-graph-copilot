
import re
import sqlglot
from sqlglot import exp


FORBIDDEN_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.TruncateTable,
    exp.Merge,
    exp.Command,
)


def extract_sql(response):
    """Extract SQL from Gemini's Markdown response."""

    match = re.search(
        r"```sql\s*(.*?)```",
        response,
        re.IGNORECASE | re.DOTALL
    )

    if not match:
        raise ValueError("No SQL code block found in Gemini response.")

    return match.group(1).strip()


def validate_sql(sql, allowed_tables):
    """Validate a generated MySQL query."""

    try:
        statements = sqlglot.parse(
            sql,
            read="mysql"
        )

        if len(statements) != 1:
            raise ValueError(
                "Only one SQL statement is allowed."
            )

        query = statements[0]

        if query is None or not isinstance(query, exp.Query):
            raise ValueError(
                "Only SELECT queries are permitted."
            )

        if any(
            isinstance(node, FORBIDDEN_NODES)
            for node in query.walk()
        ):
            raise ValueError(
                "Query contains a forbidden SQL operation."
            )

        # Collect table references.
        referenced_tables = {
            table.name.lower()
            for table in query.find_all(exp.Table)
        }

        allowed = {
            table.lower()
            for table in allowed_tables
        }

        unknown_tables = referenced_tables - allowed

        if unknown_tables:
            raise ValueError(
                f"Unknown or unauthorized tables: "
                f"{sorted(unknown_tables)}"
            )

        # Reject SELECT INTO and locking SELECT operations.
        if query.find(exp.Into):
            raise ValueError("SELECT INTO is not permitted.")

        if query.find(exp.Lock):
            raise ValueError("Locking queries are not permitted.")

        return {
            "valid": True,
            "sql": query.sql(dialect="mysql"),
            "tables": sorted(referenced_tables),
            "message": "SQL validation successful."
        }

    except ValueError:
        raise

    except sqlglot.errors.ParseError as error:
        raise ValueError(
            f"Invalid MySQL syntax: {error}"
        ) from error
