
# # from pathlib import Path

# # from knowledge_graph.graph_retriever import build_retrieval_context
# # from knowledge_graph.neo4j_retriever import get_business_context_from_neo4j

# # BASE_DIR = Path(__file__).resolve().parent.parent

# # SCHEMA_FILE = BASE_DIR / "outputs" / "database_schema.md"
# # BUSINESS_RULES_FILE = BASE_DIR / "business_rules.md"


# # def extract_table_schema(schema_text, selected_tables):
# #     """
# #     Extract only the selected tables and their columns
# #     from database_schema.md.
# #     """

# #     table_schemas = {}
# #     current_table = None

# #     for line in schema_text.splitlines():

# #         if line.startswith("## Table:"):
# #             current_table = line.replace("## Table:", "").strip()

# #             if current_table in selected_tables:
# #                 table_schemas[current_table] = []

# #         elif current_table in selected_tables:
# #             if line.startswith("|"):

# #                 # Skip Markdown table headings and separators.
# #                 if "---" in line or "Column" in line:
# #                     continue

# #                 parts = [
# #                     value.strip()
# #                     for value in line.strip("|").split("|")
# #                 ]

# #                 if len(parts) >= 4:
# #                     table_schemas[current_table].append({
# #                         "column": parts[0],
# #                         "type": parts[1],
# #                         "nullable": parts[2],
# #                         "key": parts[3]
# #                     })

# #     return table_schemas


# # def build_copilot_context(question):
# #     """
# #     Combine graph retrieval, database schema,
# #     and business rules into one context for Gemini.
# #     """

# #     if not SCHEMA_FILE.exists():
# #         raise FileNotFoundError(
# #             f"Database schema not found: {SCHEMA_FILE}"
# #         )

# #     if not BUSINESS_RULES_FILE.exists():
# #         raise FileNotFoundError(
# #             f"Business rules not found: {BUSINESS_RULES_FILE}"
# #         )

# #     # 1. Retrieve relevant graph information.
# #     retrieval = build_retrieval_context(question)

# #     if not retrieval["selected_tables"]:
# #         raise ValueError(
# #             "No relevant database tables were identified."
# #         )

# #     # 2. Read actual database schema.
# #     schema_text = SCHEMA_FILE.read_text(encoding="utf-8")

# #     selected_schema = extract_table_schema(
# #         schema_text,
# #         retrieval["selected_tables"]
# #     )

# #     missing_tables = (
# #         set(retrieval["selected_tables"]) -
# #         set(selected_schema.keys())
# #     )

# #     if missing_tables:
# #         raise ValueError(
# #             f"Schema missing for tables: {sorted(missing_tables)}"
# #         )

# #     # 3. Read business rules.
# #     business_rules = BUSINESS_RULES_FILE.read_text(
# #         encoding="utf-8"
# #     )
# #     def build_copilot_context(question):
# #         print("Querying Neo4j for Business Rules & Metrics...")
# #     # ... (Keep the existing code that loads database_schema.md) ...
    
# #     # --- REPLACED SECTION: Load Business Rules from Neo4j print("Querying Neo4j for Business Rules & Metrics...")
# #         try:
# #             business_rules_text = get_business_context_from_neo4j()
# #             print("✅ Neo4j context retrieved successfully.")
# #         except Exception as e:
# #             print(f"⚠️ Neo4j failed, falling back to static file: {e}")
# #         # Optional: Keep your old file reading code here as a fallback
# #             business_rules_text = "No business rules available."
    
# #     # ... (Combine schema_text and business_rules_text as before) ...

# #     # 4. Build structured context.
# #     context = {
# #         "question": question,
# #         "matched_tables": retrieval["matched_tables"],
# #         "selected_tables": retrieval["selected_tables"],
# #         "table_schema": selected_schema,
# #         "relationships": retrieval["relationships"],
# #         "business_rules": business_rules,
# #     }

# #     return context


# # def format_copilot_context(context):
# #     """
# #     Convert structured context into readable text
# #     for an LLM.
# #     """

# #     output = []

# #     output.append("USER QUESTION:")
# #     output.append(context["question"])

# #     output.append("\nRELEVANT DATABASE TABLES:")

# #     for table, columns in context["table_schema"].items():

# #         output.append(f"\nTABLE: {table}")

# #         for column in columns:
# #             output.append(
# #                 f"- {column['column']} "
# #                 f"({column['type']}, "
# #                 f"Nullable: {column['nullable']}, "
# #                 f"Key: {column['key']})"
# #             )

# #     output.append("\nFOREIGN KEY RELATIONSHIPS:")

# #     for relation in context["relationships"]:
# #         output.append(
# #             f"- {relation['from']} -> {relation['to']} "
# #             f"({relation.get('foreign_key', '')})"
# #         )

# #     output.append("\nBUSINESS RULES:")
# #     output.append(context["business_rules"])

# #     output.append("\nSQL GENERATION INSTRUCTIONS:")
# #     output.append(
# #         "- Generate SQL only using the supplied schema."
# #     )
# #     output.append(
# #         "- Use the correct foreign-key relationships."
# #     )
# #     output.append(
# #         "- Do not invent table or column names."
# #     )
# #     output.append(
# #         "- Use explicit JOIN conditions."
# #     )
# #     output.append(
# #         "- Avoid duplicate aggregation from one-to-many joins."
# #     )
# #     output.append(
# #         "- Generate a read-only SELECT query."
# #     )
# #     output.append(
# #         "- Return the SQL and a short explanation."
# #     )

# #     return "\n".join(output)


# # if __name__ == "__main__":

# #     question = (
# #         "Which business owner generated the highest revenue?"
# #     )

# #     context = build_copilot_context(question)

# #     final_context = format_copilot_context(context)

# #     print("\n" + "=" * 60)
# #     print("SQL COPILOT CONTEXT")
# #     print("=" * 60)

# #     print(final_context)

# #     print("\n" + "=" * 60)
# #     print("Context generated successfully!")
# #     print("=" * 60)


# import os
# from pathlib import Path
# from knowledge_graph.neo4j_retriever import get_business_context_from_neo4j

# # Define the path to your schema file
# SCHEMA_FILE = Path("outputs/database_schema.md")

# # def format_copilot_context(question: str) -> str:
# #     """
# #     Builds the full context prompt by combining the static schema 
# #     with dynamic business rules fetched from Neo4j.
# #     """
    
# #     # 1. Load the static Database Schema
# #     print("Loading database schema...")
# #     if not SCHEMA_FILE.exists():
# #         raise FileNotFoundError(f"Database schema not found: {SCHEMA_FILE}")
    
# #     schema_text = SCHEMA_FILE.read_text(encoding="utf-8")

# #     # 2. Load Business Rules dynamically from Neo4j
# #     print("Querying Neo4j for Business Rules & Metrics...")
# #     try:
# #         business_rules_text = get_business_context_from_neo4j()
# #         print("✅ Neo4j context retrieved successfully.")
# #     except Exception as e:
# #         print(f"⚠️ Neo4j failed, falling back to empty rules: {e}")
# #         business_rules_text = "No business rules available."

# #     # 3. Combine them into the final prompt context
# #     full_context = f"""
# #     You are an expert MySQL 8.0 SQL developer. 
    
# #     ### DATABASE SCHEMA
# #     {schema_text}

# #     ### BUSINESS RULES & METRICS (From Knowledge Graph)
# #     {business_rules_text}

# #     User Question: {question}
# #     """
    
# #     return full_context

# # Alias to satisfy imports across the project
# build_copilot_context = format_copilot_context

import os
from pathlib import Path
from knowledge_graph.neo4j_retriever import get_business_context_from_neo4j

# Define the path to your schema file
SCHEMA_FILE = Path("outputs/database_schema.md")

def build_copilot_context(question: str) -> str:
    """
    Builds the full context prompt by combining the static schema, 
    few-shot examples, and dynamic business rules from Neo4j.
    """
    
    # 1. Load the static Database Schema
    print("Loading database schema...")
    if not SCHEMA_FILE.exists():
        raise FileNotFoundError(f"Database schema not found: {SCHEMA_FILE}")
    
    # This defines schema_text so it can be used later
    schema_text = SCHEMA_FILE.read_text(encoding="utf-8")

    # 2. Load Business Rules dynamically from Neo4j
    print("Querying Neo4j for Business Rules & Metrics...")
    try:
        business_rules_text = get_business_context_from_neo4j()
        print("✅ Neo4j context retrieved successfully.")
    except Exception as e:
        print(f"⚠️ Neo4j failed, falling back to empty rules: {e}")
        business_rules_text = "No business rules available."

    # 3. Few-Shot Examples to prevent common LLM SQL traps
    FEW_SHOT_EXAMPLES = """
    ### EXAMPLES OF CORRECT LOGIC (Learn from these):
    
    Question: "Calculate total paid revenue per business alongside its review count. Ensure joining reviews and payments does not inflate revenue."
    Correct SQL: 
    SELECT b.business_id, 
           COALESCE(SUM(DISTINCT p.amount), 0) as total_revenue, 
           COUNT(DISTINCT r.review_id) as review_count
    FROM businesses b
    LEFT JOIN payments p ON b.business_id = p.business_id AND p.status = 'paid'
    LEFT JOIN reviews r ON b.business_id = r.business_id
    GROUP BY b.business_id;
    (Note: Use SUM(DISTINCT) or subqueries to prevent fan-out inflation when joining multiple 1-to-N tables).

    Question: "Find the top 3 businesses by revenue, including ties."
    Correct SQL:
    SELECT * FROM (
        SELECT business_id, SUM(amount) as rev, DENSE_RANK() OVER (ORDER BY SUM(amount) DESC) as rnk
        FROM payments WHERE status='paid' GROUP BY business_id
    ) WHERE rnk <= 3;
    (Note: Use DENSE_RANK() window function, not LIMIT, to handle ties).
    """

    # 4. Combine them into the final prompt context
    full_context = f"""
    You are an expert MySQL 8.0 SQL developer. 
    
    ### DATABASE SCHEMA
    {schema_text}

    {FEW_SHOT_EXAMPLES}

    ### BUSINESS RULES & METRICS (From Knowledge Graph)
    {business_rules_text}

    User Question: {question}
    """
    
    return full_context

# Alias to satisfy any import variations in the project (like format_copilot_context)
format_copilot_context = build_copilot_context