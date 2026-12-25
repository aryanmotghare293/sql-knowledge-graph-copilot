# evaluation/batch_runner.py
import json
import os
import time
import mysql.connector
from dotenv import load_dotenv
from sql_engine.copilot import run_copilot
from evaluation.test_suite import TEST_QUESTIONS

load_dotenv()

# Database connection config
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'host.docker.internal'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'booking_management_db')
}

def execute_sql(sql_query):
    """Safely executes SQL and returns status and row count."""
    try:
        # Clean up the SQL if the LLM wrapped it in markdown
        clean_sql = sql_query.replace("```sql", "").replace("```", "").strip()
        
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(clean_sql)
        rows = cursor.fetchall()
        conn.close()
        return {"status": "success", "rows_returned": len(rows)}
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def run_batch_evaluation():
    results = []
    total = len(TEST_QUESTIONS)
    
    print(f"🚀 Starting Batch Evaluation on {total} questions...")
    
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n[{i}/{total}] Processing: {question[:50]}...")
        
        entry = {
            "id": i,
            "question": question,
            "generated_sql": "",
            "execution_status": "skipped",
            "execution_details": ""
        }
        
        try:
            # 1. Generate SQL
            # Note: run_copilot usually returns a dict. Adjust if your function returns just a string.
            copilot_response = run_copilot(question) 
            
            # Extract SQL (adjust key based on your run_copilot return structure)
            if isinstance(copilot_response, dict):
                generated_sql = copilot_response.get('sql', str(copilot_response))
            else:
                generated_sql = str(copilot_response)
                
            entry["generated_sql"] = generated_sql
            
            # 2. Execute SQL
            exec_result = execute_sql(generated_sql)
            entry["execution_status"] = exec_result["status"]
            entry["execution_details"] = exec_result.get("rows_returned") or exec_result.get("error_message")
            
        except Exception as e:
            entry["execution_status"] = "copilot_failed"
            entry["execution_details"] = str(e)
            
        results.append(entry)
        
        # Save progress incrementally in case it crashes
        with open('evaluation/batch_results.json', 'w') as f:
            json.dump(results, f, indent=2)
            
        # Small delay to avoid rate limits
        time.sleep(2) 

    print("\n✅ Batch Evaluation Complete! Results saved to evaluation/batch_results.json")

if __name__ == "__main__":
    run_batch_evaluation()