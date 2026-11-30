
from sql_engine.query_executor import execute_validated_query


sql = """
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


if __name__ == "__main__":

    try:
        result = execute_validated_query(sql)

        print("\nMYSQL EXECUTION RESULT")
        print("=" * 55)

        print("Status:", result["message"])
        print("Columns:", result["columns"])
        print("Rows returned:", result["row_count"])

        print("\nActual database result:")

        for row in result["rows"]:
            print(row)

        print("\n" + "=" * 55)

    except Exception as error:
        print("\nEXECUTION FAILED:")
        print(error)
