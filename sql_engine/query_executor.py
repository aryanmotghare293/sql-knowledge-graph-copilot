
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from sql_engine.sql_validator import validate_sql


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

ALLOWED_TABLES = {
    "business_owners",
    "businesses",
    "customers",
    "employees",
    "locations",
    "services",
    "availability",
    "bookings",
    "payments",
    "reviews",
}

MAX_ROWS = 500
QUERY_TIMEOUT_MS = 10000


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def create_db_engine():

    required = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing = [
        key for key in required
        if not os.getenv(key)
    ]

    if missing:
        raise ValueError(
            f"Missing database settings in .env: {missing}"
        )

    connection_url = URL.create(
        drivername="mysql+mysqlconnector",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={
            "connection_timeout": 10
        },
    )


# Initialize database engine
engine = create_db_engine()


# --------------------------------------------------
# SQL VALIDATION AND EXECUTION
# --------------------------------------------------

def execute_validated_query(sql):

    # 1. Validate SQL before execution
    validation = validate_sql(
        sql,
        ALLOWED_TABLES
    )

    if not validation["valid"]:
        return {
            "success": False,
            "message": validation["message"],
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
        }

    validated_sql = validation["sql"]

    try:

        # 2. Connect to MySQL
        with engine.connect() as connection:

            # 3. Set query execution timeout
            connection.exec_driver_sql(
                f"SET SESSION MAX_EXECUTION_TIME = {QUERY_TIMEOUT_MS}"
            )

            # Close the setup transaction
            connection.commit()

            # 4. Execute validated SQL
            result = connection.exec_driver_sql(
                validated_sql
            )

            # 5. Extract column names
            columns = list(result.keys())

            # Fetch one extra row to detect truncation
            fetched_rows = result.fetchmany(MAX_ROWS + 1)

            truncated = len(fetched_rows) > MAX_ROWS

            rows = fetched_rows[:MAX_ROWS]

            result.close()

            # End the read transaction
            connection.rollback()

            # 6. Return results
            return {
                "success": True,
                "message": "Query executed successfully.",
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "truncated": truncated,
            }

    except Exception as error:

        return {
            "success": False,
            "message": str(error),
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
        }


# --------------------------------------------------
# STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":

    test_sql = """
    SELECT
        bo.owner_id,
        bo.owner_name,
        SUM(p.amount) AS gross_successful_payment_amount
    FROM business_owners bo
    JOIN businesses b
        ON bo.owner_id = b.owner_id
    JOIN bookings bk
        ON b.business_id = bk.business_id
    JOIN payments p
        ON bk.booking_id = p.booking_id
    WHERE p.payment_status = 'paid'
    GROUP BY bo.owner_id, bo.owner_name
    ORDER BY gross_successful_payment_amount DESC
    LIMIT 1;
    """

    output = execute_validated_query(test_sql)

    print("\nQUERY EXECUTION RESULT")
    print("=" * 55)

    print("Status:", output["message"])

    if output["success"]:

        print("Columns:", output["columns"])
        print("Rows returned:", output["row_count"])
        print("Results:")

        for row in output["rows"]:
            print(row)

        if output["truncated"]:
            print("Warning: Results were limited to 500 rows.")

    else:
        print("EXECUTION FAILED:")
        print(output["message"])
