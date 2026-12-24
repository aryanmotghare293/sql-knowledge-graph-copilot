
# import re

# from sql_engine.query_generator import generate_sql
# from sql_engine.query_executor import execute_validated_query


# def extract_sql(response):
#     """
#     Extract only SQL from Gemini's response.
#     Supports Markdown code fences and SQL headings.
#     """

#     # Convert Gemini response object into text
#     if hasattr(response, "text"):
#         text = response.text
#     else:
#         text = str(response)

#     text = text.strip()

#     # First preference: extract SQL inside Markdown code fences
#     fenced_match = re.search(
#         r"```(?:sql)?\s*(.*?)```",
#         text,
#         flags=re.IGNORECASE | re.DOTALL
#     )

#     if fenced_match:
#         sql = fenced_match.group(1).strip()

#     else:
#         # Fallback: remove SQL heading and explanation
#         sql = re.sub(
#             r"^\s*SQL\s*:\s*",
#             "",
#             text,
#             flags=re.IGNORECASE
#         )

#         sql = re.split(
#             r"\bEXPLANATION\s*:",
#             sql,
#             maxsplit=1,
#             flags=re.IGNORECASE
#         )[0].strip()

#     # Remove any remaining Markdown fences
#     sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
#     sql = re.sub(r"\s*```$", "", sql)

#     return sql.strip()

# def run_copilot(question):
#     """
#     Complete SQL Copilot pipeline:
#     Question -> Knowledge Graph -> Gemini -> Validator -> MySQL
#     """

#     print("\n" + "=" * 60)
#     print("SQL KNOWLEDGE GRAPH COPILOT")
#     print("=" * 60)

#     print("\nUser Question:", question)

#     try:

#         # STEP 1: Generate SQL using Knowledge Graph context and Gemini
#         print("\n[1/3] Generating SQL using Gemini...")

#         response = generate_sql(question)
#         sql = extract_sql(response)

#         if not sql:
#             return {
#                 "success": False,
#                 "message": "Gemini returned an empty SQL response."
#             }

#         print("\nGenerated SQL:")
#         print("-" * 60)
#         print(sql)

#         # STEP 2: Validate and execute SQL
#         # execute_validated_query performs validation internally
#         print("\n[2/3] Validating SQL and executing in MySQL...")

#         execution = execute_validated_query(sql)

#         if not execution["success"]:
#             return {
#                 "success": False,
#                 "message": execution["message"],
#                 "sql": sql
#             }

#         # STEP 3: Return final results
#         print("\n[3/3] Query executed successfully.")

#         return {
#             "success": True,
#             "question": question,
#             "sql": sql,
#             "columns": execution["columns"],
#             "rows": execution["rows"],
#             "row_count": execution["row_count"],
#             "truncated": execution["truncated"],
#             "message": "Question answered successfully."
#         }

#     except Exception as error:

#         return {
#             "success": False,
#             "message": str(error)
#         }


# # --------------------------------------------------
# # TEST THE COMPLETE COPILOT
# # --------------------------------------------------

# if __name__ == "__main__":

#     question = "Which business owners have the highest average revenue per completed booking, and how many completed bookings do they have?"

#     result = run_copilot(question)

#     print("\n" + "=" * 60)
#     print("FINAL COPILOT RESPONSE")
#     print("=" * 60)

#     if result["success"]:

#         print("\nQuestion:", result["question"])
#         print("\nGenerated SQL:")
#         print(result["sql"])

#         print("\nDatabase Results:")
#         print("Columns:", result["columns"])

#         for row in result["rows"]:
#             print(row)

#         print("\nRows returned:", result["row_count"])

#         if result["truncated"]:
#             print("Warning: Results were limited to 500 rows.")

#         print("\nStatus:", result["message"])

#     else:
#         print("\nCOPILOT FAILED:")
#         print(result["message"])



import re
from sql_engine.query_generator import generate_sql
from sql_engine.query_executor import execute_validated_query


def extract_sql(response):
    """Extract only SQL from Gemini's response."""
    if hasattr(response, "text"):
        text = response.text
    else:
        text = str(response)

    text = text.strip()

    # First preference: extract SQL inside Markdown code fences
    fenced_match = re.search(r"```(?:sql)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced_match:
        sql = fenced_match.group(1).strip()
    else:
        # Fallback: remove SQL heading and explanation
        sql = re.sub(r"^\s*SQL\s*:\s*", "", text, flags=re.IGNORECASE)
        sql = re.split(r"\bEXPLANATION\s*:", sql, maxsplit=1, flags=re.IGNORECASE)[0].strip()

    # Remove any remaining Markdown fences just in case
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)
    
    return sql.strip()


def run_copilot(question, max_retries=2):
    """
    Complete SQL Copilot pipeline with Programmatic Self-Correction.
    """
    print("\n" + "=" * 60)
    print("SQL KNOWLEDGE GRAPH COPILOT (with Self-Correction)")
    print("=" * 60)
    print("\nUser Question:", question)

    attempt = 0
    last_error = None
    last_sql = None

    while attempt <= max_retries:
        attempt_msg = f" (Attempt {attempt + 1}/{max_retries + 1})" if attempt > 0 else ""
        print(f"\n[1/3] Generating SQL using Gemini{attempt_msg}...")

        # Build error context if this is a retry
        error_context = None
        if attempt > 0 and last_sql and last_error:
            error_context = {
                'failed_sql': last_sql,
                'error_message': last_error
            }

        # Generate SQL (with or without error context)
        response = generate_sql(question, error_context=error_context)
        sql = extract_sql(response)

        if not sql:
            return {
                "success": False,
                "message": "Gemini returned an empty SQL response.",
                "attempts": attempt + 1
            }

        print("\nGenerated SQL:")
        print("-" * 60)
        print(sql)

        print(f"\n[2/3] Validating and executing in MySQL{attempt_msg}...")
        execution = execute_validated_query(sql)

        if execution["success"]:
            print("\n[3/3] Query executed successfully.")
            return {
                "success": True,
                "question": question,
                "sql": sql,
                "columns": execution["columns"],
                "rows": execution["rows"],
                "row_count": execution["row_count"],
                "truncated": execution.get("truncated", False),
                "message": "Question answered successfully.",
                "attempts": attempt + 1
            }

        # Execution failed - prepare for retry
        last_error = execution.get("message", "Unknown execution error")
        last_sql = sql
        print(f"\n❌ Execution Failed: {last_error}")
        
        if attempt < max_retries:
            print("🔄 Triggering Self-Correction Loop...")
        else:
            print("❌ Max retries reached. Giving up.")
            
        attempt += 1

    # Exhausted all retries
    return {
        "success": False,
        "message": f"Failed after {max_retries + 1} attempts. Last error: {last_error}",
        "sql": last_sql,
        "attempts": attempt
    }


# --------------------------------------------------
# TEST THE COMPLETE COPILOT
# --------------------------------------------------
# if __name__ == "__main__":
#     question = "Which business owners have the highest average revenue per completed booking?"
#     result = run_copilot(question)
    
#     print("\n" + "=" * 60)
#     print("FINAL COPILOT RESPONSE")
#     print("=" * 60)
#     if result["success"]:
#         print(f"\n✅ Success on attempt {result['attempts']}")
#         print("\nGenerated SQL:\n", result["sql"])
#     else:
#         print(f"\n❌ Failed after {result['attempts']} attempts.")
#         print("Error:", result["message"])

if __name__ == "__main__":
    # This question intentionally asks for a non-existent column ('age')
    question = "What is the average age of customers who have made a paid booking?"
    result = run_copilot(question)
    
    print("\n" + "=" * 60)
    print("FINAL COPILOT RESPONSE")
    print("=" * 60)
    if result["success"]:
        print(f"\n✅ Success on attempt {result['attempts']}")
        print("\nGenerated SQL:\n", result["sql"])
    else:
        print(f"\n❌ Failed after {result['attempts']} attempts.")
        print("Error:", result["message"])
