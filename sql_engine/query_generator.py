
# # import sys
# # from pathlib import Path

# # # Get project root directory
# # BASE_DIR = Path(__file__).resolve().parent.parent

# # # Add project root to Python import path
# # sys.path.insert(0, str(BASE_DIR))

# # from knowledge_graph.context_builder import (
# #     build_copilot_context,
# #     format_copilot_context
# # )

# # from llm.llm_client import generate_response


# # def build_sql_prompt(question, context_text):

# #     prompt = f"""
# # You are an expert MySQL 8.0 SQL developer
# # and business data analyst.

# # Your task is to convert the user's business question
# # into an accurate MySQL query.

# # USER QUESTION:
# # {question}

# # RETRIEVED DATABASE CONTEXT:
# # {context_text}

# # IMPORTANT INSTRUCTIONS:

# # 1. Generate SQL compatible with MySQL 8.0.
# # 2. Use only tables and columns in the supplied context.
# # 3. Follow the supplied foreign-key relationships.
# # 4. Never invent table names or column names.
# # 5. Use explicit JOIN conditions.
# # 6. Follow the business rules carefully.
# # 7. Avoid duplicate aggregation from one-to-many joins.
# # 8. Use appropriate GROUP BY and ORDER BY clauses.
# # 9. Use read-only SELECT statements only.
# # 10. Never generate INSERT, UPDATE, DELETE, DROP,
# #     ALTER, CREATE, TRUNCATE, or other write operations.
# # 11. Do not use multiple SQL statements.
# # 12. If the supplied context is insufficient, explain
# #     what information is missing instead of guessing.

# # OUTPUT FORMAT:

# # SQL:
# # ```sql
# # Your generated SQL query
# # ```

# # EXPLANATION:
# # A short explanation of how the query works
# # and which business rules it follows.

# # Do not execute the query.
# # """

# #     return prompt


# # def generate_sql(question):

# #     print("\nBuilding database context...")

# #     # Step 1: Retrieve relevant schema and business rules.
# #     context = build_copilot_context(question)

# #     # Step 2: Format context for Gemini.
# #     context_text = format_copilot_context(context)

# #     print("Context prepared successfully.")

# #     # Step 3: Build Gemini prompt.
# #     prompt = build_sql_prompt(
# #         question,
# #         context_text
# #     )

# #     print("\nSending question to Gemini...")

# #     # Step 4: Generate SQL.
# #     response = generate_response(prompt)

# #     return response


# # if __name__ == "__main__":

# #     question = (
# #         "Which business owner generated the highest revenue?"
# #     )

# #     try:
# #         result = generate_sql(question)

# #         print("\n" + "=" * 65)
# #         print("GEMINI SQL GENERATION RESULT")
# #         print("=" * 65)

# #         print(result)

# #         print("\n" + "=" * 65)
# #         print("SQL generation completed.")
# #         print("Query has NOT been executed.")
# #         print("=" * 65)

# #     except Exception as error:
# #         print("\nERROR:")
# #         print(error)


# #Replaceing the  entire sql_engine/query_generator.py with this version. 
# # The key change is the new build_sql_correction_prompt function and the 
# # ability for generate_sql to accept an optional error_context parameter.
# import sys
# from pathlib import Path

# # Get project root directory
# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.insert(0, str(BASE_DIR))

# from knowledge_graph.context_builder import (
#     build_copilot_context,
#     format_copilot_context
# )
# from llm.llm_client import generate_response


# def build_sql_prompt(question, context_text):
#     """Initial SQL generation prompt."""
#     prompt = f"""
# You are an expert MySQL 8.0 SQL developer and business data analyst.

# Your task is to convert the user's business question into an accurate MySQL query.

# USER QUESTION:
# {question}

# RETRIEVED DATABASE CONTEXT:
# {context_text}

# IMPORTANT INSTRUCTIONS:
# 1. Generate SQL compatible with MySQL 8.0.
# 2. Use only tables and columns in the supplied context.
# 3. Follow the supplied foreign-key relationships.
# 4. Never invent table names or column names.
# 5. Use explicit JOIN conditions.
# 6. Follow the business rules carefully.
# 7. Avoid duplicate aggregation from one-to-many joins.
# 8. Use appropriate GROUP BY and ORDER BY clauses.
# 9. Use read-only SELECT statements only.
# 10. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, or other write operations.
# 11. Do not use multiple SQL statements.
# 12. If the supplied context is insufficient, explain what information is missing instead of guessing.

# OUTPUT FORMAT:

# SQL:
# ```sql
# Your generated SQL query


import sys
from pathlib import Path

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from knowledge_graph.context_builder import (
    build_copilot_context,
    format_copilot_context
)
from llm.llm_client import generate_response


def build_sql_prompt(question, context_text):
    """Initial SQL generation prompt."""
    prompt = f"""You are an expert MySQL 8.0 SQL developer and business data analyst.

Your task is to convert the user's business question into an accurate MySQL query.

USER QUESTION:
{question}

RETRIEVED DATABASE CONTEXT:
{context_text}

IMPORTANT INSTRUCTIONS:
1. Generate SQL compatible with MySQL 8.0.
2. Use only tables and columns in the supplied context.
3. Follow the supplied foreign-key relationships.
4. Never invent table names or column names.
5. Use explicit JOIN conditions.
6. Follow the business rules carefully.
7. Avoid duplicate aggregation from one-to-many joins.
8. Use appropriate GROUP BY and ORDER BY clauses.
9. Use read-only SELECT statements only.
10. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, or other write operations.
11. Do not use multiple SQL statements.
12. If the supplied context is insufficient, explain what information is missing instead of guessing.

OUTPUT FORMAT:
Provide the SQL query inside a markdown code block.
Followed by a brief EXPLANATION of how the query works and which business rules it follows.

Do not execute the query.
"""
    return prompt


def build_sql_correction_prompt(question, context_text, failed_sql, error_message):
    """Self-correction prompt: asks Gemini to fix its own SQL based on the error."""
    prompt = f"""You are an expert MySQL 8.0 SQL developer and business data analyst.

Your previous SQL query failed to execute. You must now fix it.

USER QUESTION:
{question}

RETRIEVED DATABASE CONTEXT:
{context_text}

YOUR PREVIOUS SQL (FAILED):
{failed_sql}

ERROR MESSAGE FROM DATABASE:
{error_message}

CORRECTION INSTRUCTIONS:
1. Analyze the error message carefully.
2. Identify the exact cause of the failure (e.g., wrong column name, invalid join, syntax error).
3. Fix the SQL to resolve the error.
4. Ensure the corrected SQL still answers the original question correctly.
5. Follow all the same business rules and constraints as before.
6. Use only tables and columns that exist in the database context.

OUTPUT FORMAT:
Provide the corrected SQL query inside a markdown code block.
Followed by a brief EXPLANATION of what was wrong and how you fixed it.

Do not execute the query.
"""
    return prompt


def generate_sql(question, error_context=None):
    """
    Generate SQL using Gemini.
    
    Args:
        question: The user's natural language question
        error_context: Optional dict with 'failed_sql' and 'error_message' for self-correction
    
    Returns:
        Gemini response object
    """
    print("\nBuilding database context...")
    
    # Step 1: Retrieve relevant schema and business rules
    context = build_copilot_context(question)
    
    # Step 2: Format context for Gemini
    context_text = format_copilot_context(context)
    
    print("Context prepared successfully.")
    
    # Step 3: Build prompt (initial or correction)
    if error_context:
        print("\n[RETRY] Building self-correction prompt...")
        prompt = build_sql_correction_prompt(
            question,
            context_text,
            error_context['failed_sql'],
            error_context['error_message']
        )
    else:
        print("\nBuilding initial SQL prompt...")
        prompt = build_sql_prompt(question, context_text)
    
    print("\nSending to Gemini...")
    
    # Step 4: Generate SQL
    response = generate_response(prompt)
    
    return response


if __name__ == "__main__":
    question = "Which business owner generated the highest revenue?"
    
    try:
        result = generate_sql(question)
        
        print("\n" + "=" * 65)
        print("GEMINI SQL GENERATION RESULT")
        print("=" * 65)
        print(result)
        print("\n" + "=" * 65)
        
    except Exception as error:
        print("\nERROR:")
        print(error)