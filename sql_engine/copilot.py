
import re

from sql_engine.query_generator import generate_sql
from sql_engine.query_executor import execute_validated_query


def extract_sql(response):
    """
    Extract only SQL from Gemini's response.
    Supports Markdown code fences and SQL headings.
    """

    # Convert Gemini response object into text
    if hasattr(response, "text"):
        text = response.text
    else:
        text = str(response)

    text = text.strip()

    # First preference: extract SQL inside Markdown code fences
    fenced_match = re.search(
        r"```(?:sql)?\s*(.*?)```",
        text,
        flags=re.IGNORECASE | re.DOTALL
    )

    if fenced_match:
        sql = fenced_match.group(1).strip()

    else:
        # Fallback: remove SQL heading and explanation
        sql = re.sub(
            r"^\s*SQL\s*:\s*",
            "",
            text,
            flags=re.IGNORECASE
        )

        sql = re.split(
            r"\bEXPLANATION\s*:",
            sql,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0].strip()

    # Remove any remaining Markdown fences
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()

def run_copilot(question):
    """
    Complete SQL Copilot pipeline:
    Question -> Knowledge Graph -> Gemini -> Validator -> MySQL
    """

    print("\n" + "=" * 60)
    print("SQL KNOWLEDGE GRAPH COPILOT")
    print("=" * 60)

    print("\nUser Question:", question)

    try:

        # STEP 1: Generate SQL using Knowledge Graph context and Gemini
        print("\n[1/3] Generating SQL using Gemini...")

        response = generate_sql(question)
        sql = extract_sql(response)

        if not sql:
            return {
                "success": False,
                "message": "Gemini returned an empty SQL response."
            }

        print("\nGenerated SQL:")
        print("-" * 60)
        print(sql)

        # STEP 2: Validate and execute SQL
        # execute_validated_query performs validation internally
        print("\n[2/3] Validating SQL and executing in MySQL...")

        execution = execute_validated_query(sql)

        if not execution["success"]:
            return {
                "success": False,
                "message": execution["message"],
                "sql": sql
            }

        # STEP 3: Return final results
        print("\n[3/3] Query executed successfully.")

        return {
            "success": True,
            "question": question,
            "sql": sql,
            "columns": execution["columns"],
            "rows": execution["rows"],
            "row_count": execution["row_count"],
            "truncated": execution["truncated"],
            "message": "Question answered successfully."
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }


# --------------------------------------------------
# TEST THE COMPLETE COPILOT
# --------------------------------------------------

if __name__ == "__main__":

    question = "Which business owners have the highest average revenue per completed booking, and how many completed bookings do they have?"

    result = run_copilot(question)

    print("\n" + "=" * 60)
    print("FINAL COPILOT RESPONSE")
    print("=" * 60)

    if result["success"]:

        print("\nQuestion:", result["question"])
        print("\nGenerated SQL:")
        print(result["sql"])

        print("\nDatabase Results:")
        print("Columns:", result["columns"])

        for row in result["rows"]:
            print(row)

        print("\nRows returned:", result["row_count"])

        if result["truncated"]:
            print("Warning: Results were limited to 500 rows.")

        print("\nStatus:", result["message"])

    else:
        print("\nCOPILOT FAILED:")
        print(result["message"])

