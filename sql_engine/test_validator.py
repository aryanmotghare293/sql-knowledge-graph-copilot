
from sql_engine.sql_validator import (
    extract_sql,
    validate_sql
)

gemini_response = """
SQL:
```sql
SELECT bo.owner_name, SUM(p.amount) AS total
FROM business_owners bo
JOIN businesses b ON bo.owner_id = b.owner_id
JOIN bookings bk ON b.business_id = bk.business_id
JOIN payments p ON bk.booking_id = p.booking_id
WHERE p.payment_status = 'paid'
GROUP BY bo.owner_id, bo.owner_name
ORDER BY total DESC
LIMIT 1;
```
"""

allowed_tables = [
    "business_owners",
    "businesses",
    "bookings",
    "payments"
]

sql = extract_sql(gemini_response)

result = validate_sql(sql, allowed_tables)

print("\nVALIDATION RESULT")
print(result)
