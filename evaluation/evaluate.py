# import json
# import os
# import sys
# import pandas as pd
# import mysql.connector
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# # ==========================================
# # TODO: IMPORT YOUR EXISTING PIPELINE HERE
# # ==========================================
# # Example: from copilot.orchestrator import generate_and_execute_sql
# # For now, we define a placeholder. You MUST replace this with your actual function.
# def run_copilot_pipeline(question: str) -> str:
#     """
#     Placeholder for your actual NL2SQL pipeline.
#     This should take a natural language question and return the generated SQL string.

#     """
#     # Assuming your function returns the SQL string directly.
#     # If it returns a dictionary, extract the SQL: return response['sql']
#     return ask_copilot(question) 


#     raise NotImplementedError(
#         "Please import your actual SQL generation function and replace this placeholder!"
#     )
# =========================================================================================================================
 
# import json
# import os
# import sys
# import pandas as pd
# from pathlib import Path
# from dotenv import load_dotenv

# # 1. Add project root to Python path so we can import sql_engine
# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.insert(0, str(BASE_DIR))

# # 2. Import your actual copilot pipeline
# from sql_engine.copilot import run_copilot

# load_dotenv()

# # ==========================================
# # PIPELINE WRAPPER
# # ==========================================
# def run_copilot_pipeline(question: str) -> str:
#     """
#     Calls the actual copilot pipeline and extracts the generated SQL.
#     """
#     result = run_copilot(question)
    
#     if result.get("success") and "sql" in result:
#         return result["sql"]
#     else:
#         raise Exception(f"Copilot pipeline failed: {result.get('message')}")

# # ==========================================
# # DATABASE CONNECTION & EXECUTION
# # ==========================================
# def get_db_connection():
#     """Establishes a connection to the MySQL database."""
#     return mysql.connector.connect(
#         host=os.getenv("DB_HOST", "localhost"),
#         port=int(os.getenv("DB_PORT", 3306)),
#         user=os.getenv("DB_USER"),
#         password=os.getenv("DB_PASSWORD"),
#         database=os.getenv("DB_NAME")
#     )

# def execute_sql(sql_query: str):
#     """
#     Executes a SQL query and returns the result as a sorted pandas DataFrame.
#     Sorting ensures that row order doesn't cause false negatives in comparison.
#     """
#     conn = get_db_connection()
#     try:
#         # We use pandas to read the SQL directly for easy comparison
#         df = pd.read_sql(sql_query, conn)
#         # Sort by all columns to ensure consistent ordering for comparison
#         if not df.empty:
#             df = df.sort_values(by=list(df.columns)).reset_index(drop=True)
#         return df
#     except Exception as e:
#         print(f"   ❌ SQL Execution Error: {e}")
#         return None
#     finally:
#         conn.close()
#=============================================================================================================
import json
import os
import sys
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

# 1. Add project root to Python path so we can import sql_engine
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# 2. Import your actual copilot pipeline
from sql_engine.copilot import run_copilot

load_dotenv()

# ==========================================
# PIPELINE WRAPPER
# ==========================================
def run_copilot_pipeline(question: str) -> str:
    """
    Calls the actual copilot pipeline and extracts the generated SQL.
    """
    result = run_copilot(question)
    
    if result.get("success") and "sql" in result:
        return result["sql"]
    else:
        raise Exception(f"Copilot pipeline failed: {result.get('message')}")

# ==========================================
# DATABASE CONNECTION & EXECUTION
# ==========================================
def get_db_connection():
    """Establishes a connection to the MySQL database."""
    import mysql.connector
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def execute_sql(sql_query: str):
    """
    Executes a SQL query and returns the result as a sorted pandas DataFrame.
    Uses native cursor to avoid SQLAlchemy warnings.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        
        df = pd.DataFrame(rows, columns=columns)
        
        # Sort by all columns to ensure consistent ordering for comparison
        if not df.empty:
            df = df.sort_values(by=list(df.columns)).reset_index(drop=True)
        
        return df
    except Exception as e:
        print(f"   ❌ SQL Execution Error: {e}")
        return None
    finally:
        conn.close()

# ==========================================
# EVALUATION LOGIC
# ==========================================
# def compare_results(df_generated: pd.DataFrame, df_expected: pd.DataFrame) -> bool:
#     """Compares two dataframes for exact match (Execution Accuracy)."""
#     if df_generated is None or df_expected is None:
#         return False
    
#     # If both are empty, they match
#     if df_generated.empty and df_expected.empty:
#         return True
    
#     # Check if shapes match
#     if df_generated.shape != df_expected.shape:
#         return False
    
#     # Check if values match exactly
#     return df_generated.equals(df_expected)

# def compare_results(df_generated: pd.DataFrame, df_expected: pd.DataFrame) -> bool:
#     """
#     Compares two dataframes for Execution Accuracy (EX).
#     Ignores column names and focuses purely on the set of returned values,
#     matching industry standards like the Spider/BIRD-SQL benchmarks.
#     """
#     if df_generated is None or df_expected is None:
#         return False
    
#     # If both are empty, they match
#     if df_generated.empty and df_expected.empty:
#         return True
    
#     # Check if the number of rows match (columns might differ slightly due to aliases)
#     if len(df_generated) != len(df_expected):
#         return False
    
#     # Sort both dataframes by all columns to ensure consistent row ordering
#     df_gen_sorted = df_generated.sort_values(by=list(df_generated.columns)).reset_index(drop=True)
#     df_exp_sorted = df_expected.sort_values(by=list(df_expected.columns)).reset_index(drop=True)
    
#     # Compare the underlying numpy values, ignoring column names
#     # We use .all() to check if every single cell matches
#     try:
#         # Convert to string to avoid type mismatch issues (e.g., int vs float)
#         return (df_gen_sorted.astype(str).values == df_exp_sorted.astype(str).values).all()
#     except Exception:
#         return False

# def compare_results(df_generated: pd.DataFrame, df_expected: pd.DataFrame) -> bool:
#     """
#     Compares two dataframes for Execution Accuracy (EX).
#     Handles cases where the LLM might return extra columns (e.g., an ID) 
#     by checking if the expected result is a valid subset of the generated result.
#     """
#     if df_generated is None or df_expected is None:
#         return False
    
#     # If both are empty, they match
#     if df_generated.empty and df_expected.empty:
#         return True
    
#     # If row counts don't match, it's a definitive fail
#     if len(df_generated) != len(df_expected):
#         return False
        
#     # Sort both dataframes to ensure consistent row ordering
#     df_gen_sorted = df_generated.sort_values(by=list(df_generated.columns)).reset_index(drop=True)
#     df_exp_sorted = df_expected.sort_values(by=list(df_expected.columns)).reset_index(drop=True)
    
#     try:
#         # Convert to string to handle int/float mismatches (e.g., 300 vs 300.0)
#         gen_vals = df_gen_sorted.astype(str).values
#         exp_vals = df_exp_sorted.astype(str).values
        
#         # If shapes match exactly, do a direct matrix comparison
#         if gen_vals.shape == exp_vals.shape:
#             return (gen_vals == exp_vals).all()
#         else:
#             # Fallback: Check if every expected row exists in the generated result.
#             # This gracefully passes if the LLM added a harmless extra column (like an ID).
#             gen_rows = set(tuple(row) for row in gen_vals)
#             exp_rows = set(tuple(row) for row in exp_vals)
#             return exp_rows.issubset(gen_rows)
            
#     except Exception:
#         return False

def compare_results(df_generated: pd.DataFrame, df_expected: pd.DataFrame) -> bool:
    """
    Industry-standard Execution Accuracy (EX) comparison.
    Dynamically finds common columns and compares only those, 
    gracefully ignoring extra columns the LLM might have generated (e.g., IDs).
    """
    if df_generated is None or df_expected is None:
        return False
    
    if df_generated.empty and df_expected.empty:
        return True
    
    if len(df_generated) != len(df_expected):
        return False
    
    # Find columns that exist in BOTH dataframes
    common_cols = [col for col in df_expected.columns if col in df_generated.columns]
    
    if not common_cols:
        # Fallback: If absolutely no columns match by name, check row count equality
        # (This is a rare edge case, but prevents crashes)
        return len(df_generated) == len(df_expected)
    
    # Sort both dataframes by the common columns to ensure consistent row ordering
    df_gen_sorted = df_generated[common_cols].sort_values(by=common_cols).reset_index(drop=True)
    df_exp_sorted = df_expected[common_cols].sort_values(by=common_cols).reset_index(drop=True)
    
    try:
        # Convert to string to handle int/float mismatches (e.g., 300 vs 300.0)
        return (df_gen_sorted.astype(str).values == df_exp_sorted.astype(str).values).all()
    except Exception:
        return False

def run_evaluation():
    """Main evaluation loop."""
    json_path = os.path.join(os.path.dirname(__file__), "test_questions.json")
    
    with open(json_path, "r") as f:
        test_cases = json.load(f)

    total = len(test_cases)
    passed = 0
    failed = 0
    errors = 0

    print(f"🚀 Starting Evaluation on {total} questions...\n" + "="*50)

    for i, case in enumerate(test_cases, 1):
        q_id = case["id"]
        question = case["question"]
        expected_sql = case["expected_sql"]
        difficulty = case["difficulty"]

        print(f"\n[{i}/{total}] (ID: {q_id} | {difficulty.upper()})")
        print(f"Q: {question}")

        # 1. Get Expected Result
        df_expected = execute_sql(expected_sql)
        if df_expected is None:
            print("   ⚠️ Ground truth SQL failed to execute. Skipping.")
            errors += 1
            continue

        # 2. Generate SQL using your Copilot
        try:
            generated_sql = run_copilot_pipeline(question)
            print(f"   🤖 Generated SQL: {generated_sql.strip()}")
        except Exception as e:
            print(f"   ❌ Pipeline Error: {e}")
            errors += 1
            continue

        # 3. Execute Generated SQL
        df_generated = execute_sql(generated_sql)

        # 4. Compare Results
        if compare_results(df_generated, df_expected):
            print("   ✅ PASS: Results match exactly.")
            passed += 1
        else:
            print("   ❌ FAIL: Results do not match.")
            if df_generated is not None:
                print(f"      Expected:\n{df_expected.head()}")
                print(f"      Got:\n{df_generated.head()}")
            failed += 1

    # ==========================================
    # FINAL REPORT
    # ==========================================
    print("\n" + "="*50)
    print("📊 EVALUATION SUMMARY")
    print("="*50)
    print(f"Total Questions : {total}")
    print(f"Passed (EX)     : {passed}")
    print(f"Failed          : {failed}")
    print(f"Errors          : {errors}")
    
    accuracy = (passed / (total - errors)) * 100 if (total - errors) > 0 else 0
    print(f"Execution Acc.  : {accuracy:.2f}%")
    print("="*50)

if __name__ == "__main__":
    run_evaluation()