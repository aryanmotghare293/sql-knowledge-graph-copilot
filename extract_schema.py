
import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Aryan@2611",
    database="booking_management_db"
)

cursor = conn.cursor(dictionary=True)

cursor.execute("""
SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE,
       IS_NULLABLE, COLUMN_KEY
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, ORDINAL_POSITION
""")
columns = cursor.fetchall()

cursor.execute("""
SELECT TABLE_NAME, COLUMN_NAME,
       REFERENCED_TABLE_NAME,
       REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME
""")
relationships = cursor.fetchall()

tables = {}

for col in columns:
    table = col["TABLE_NAME"]
    tables.setdefault(table, []).append(col)

with open("database_schema.md", "w", encoding="utf-8") as f:
    f.write("# Booking Management Database Schema\n\n")

    for table, cols in tables.items():
        f.write(f"## Table: {table}\n\n")
        f.write("| Column | Type | Nullable | Key |\n")
        f.write("|---|---|---|---|\n")

        for col in cols:
            f.write(
                f"| {col['COLUMN_NAME']} "
                f"| {col['COLUMN_TYPE']} "
                f"| {col['IS_NULLABLE']} "
                f"| {col['COLUMN_KEY']} |\n"
            )

        f.write("\n")

    f.write("## Foreign Key Relationships\n\n")

    for rel in relationships:
        f.write(
            f"- {rel['TABLE_NAME']}."
            f"{rel['COLUMN_NAME']} → "
            f"{rel['REFERENCED_TABLE_NAME']}."
            f"{rel['REFERENCED_COLUMN_NAME']}\n"
        )

cursor.close()
conn.close()

print("database_schema.md generated successfully!")
