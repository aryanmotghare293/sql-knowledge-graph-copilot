# import json
# import os
# from neo4j import GraphDatabase
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# def ingest_schema_into_neo4j():
#     # 1. Get credentials from .env
#     uri = os.getenv("NEO4J_URI", "bolt://host.docker.internal:7687")
#     user = os.getenv("NEO4J_USER", "neo4j")
#     password = os.getenv("NEO4J_PASSWORD", "copilot123")
    
#     print(f"Connecting to Neo4j at {uri}...")
#     driver = GraphDatabase.driver(uri, auth=(user, password))
    
#     # 2. Load the metadata generated in Phase 1
#     json_path = 'outputs/database_metadata.json'
#     print(f"Reading metadata from {json_path}...")
    
#     with open(json_path, 'r') as f:
#         metadata = json.load(f)
        
#     tables = metadata.get('tables', {})
    
#     # 3. Run Cypher queries to build the graph
#     with driver.session() as session:
#         print("Clearing existing graph data...")
#         session.run("MATCH (n) DETACH DELETE n")
        
#         print("Ingesting Tables and Columns...")
#         for table_name, table_info in tables.items():
#             # Create Table Node
#             session.run("MERGE (t:Table {name: $name})", name=table_name)
            
#             # Create Column Nodes and link them
#             columns = table_info.get('columns', [])
            
#             # Smart check: Handle both list and dict formats for columns
#             if isinstance(columns, dict):
#                 columns_to_process = columns.items()
#             else:
#                 columns_to_process = []
#                 for col in columns:
#                     if isinstance(col, dict):
#                         columns_to_process.append((col.get('name', 'unknown'), col))
#                     else:
#                         columns_to_process.append((str(col), {'type': 'varchar'}))

#             for col_name, col_info in columns_to_process:
#                 col_type = col_info.get('type', 'varchar') if isinstance(col_info, dict) else 'varchar'
                
#                 session.run("""
#                     MERGE (c:Column {name: $col_name, type: $col_type})
#                     MERGE (t:Table {name: $table_name})
#                     MERGE (t)-[:HAS_COLUMN]->(c)
#                 """, col_name=col_name, col_type=col_type, table_name=table_name)
                
#             print(f"   ✅ Processed table: {table_name}")
            
#     driver.close()
#     print("\n🎉 Schema successfully ingested into Neo4j!")

# if __name__ == "__main__":
#     ingest_schema_into_neo4j()


import json
import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------
# HUMAN-CURATED SEMANTIC LAYER (the "Knowledge" in Knowledge Graph)
# These are the business rules & metrics your benchmark relies on.
# ---------------------------------------------------------------
BUSINESS_RULES = [
    {
        "name": "Paid Payment Rule",
        "logic": "payments.payment_status = 'paid'",
        "uses_columns": [("payment_status", "payments")],
    },
    {
        "name": "Completed Booking Rule",
        "logic": "bookings.booking_status = 'completed'",
        "uses_columns": [("booking_status", "bookings")],
    },
    {
        "name": "Revenue Definition",
        "logic": "SUM(payments.amount) WHERE payment_status = 'paid'",
        "uses_columns": [("amount", "payments"), ("payment_status", "payments")],
    },
]

METRICS = [
    {
        "name": "Total Revenue",
        "depends_on_rule": "Revenue Definition",
    },
    {
        "name": "Average Revenue per Completed Booking",
        "depends_on_rule": "Revenue Definition",
    },
    {
        "name": "Completed Bookings Count",
        "depends_on_rule": "Completed Booking Rule",
    },
]


def ingest_schema_into_neo4j():
    uri = os.getenv("NEO4J_URI", "bolt://host.docker.internal:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "copilot123")

    print(f"Connecting to Neo4j at {uri}...")
    driver = GraphDatabase.driver(uri, auth=(user, password))

    json_path = "outputs/database_metadata.json"
    print(f"Reading metadata from {json_path}...")
    with open(json_path, "r") as f:
        metadata = json.load(f)

    tables = metadata.get("tables", {})

    with driver.session() as session:
        print("Clearing existing graph data...")
        session.run("MATCH (n) DETACH DELETE n")

        # ---- 1. Tables + Columns ----
        print("Ingesting Tables and Columns...")
        for table_name, table_info in tables.items():
            session.run("MERGE (t:Table {name: $name})", name=table_name)
            columns = table_info.get("columns", [])
            if isinstance(columns, dict):
                columns_to_process = columns.items()
            else:
                columns_to_process = []
                for col in columns:
                    if isinstance(col, dict):
                        columns_to_process.append((col.get("name", "unknown"), col))
                    else:
                        columns_to_process.append((str(col), {"type": "varchar"}))

            for col_name, col_info in columns_to_process:
                col_type = col_info.get("type", "varchar") if isinstance(col_info, dict) else "varchar"
                session.run(
                    "MERGE (c:Column {name: $col_name, table: $table_name, type: $col_type}) "
                    "MERGE (t:Table {name: $table_name}) "
                    "MERGE (t)-[:HAS_COLUMN]->(c)",
                    col_name=col_name, col_type=col_type, table_name=table_name,
                )

        # ---- 2. Foreign Key edges (Table -> Table) ----
        print("Ingesting FOREIGN_KEY relationships...")
        for table_name, table_info in tables.items():
            fks = table_info.get("foreign_keys", [])
            if not isinstance(fks, list):
                continue
            for fk in fks:
                if not isinstance(fk, dict):
                    continue
                ref_table = fk.get("referenced_table") or fk.get("ref_table")
                ref_col = fk.get("referenced_column") or fk.get("ref_column")
                col = fk.get("column") or fk.get("local_column")
                if ref_table and col:
                    session.run(
                        "MERGE (a:Table {name: $src}) "
                        "MERGE (b:Table {name: $dst}) "
                        "MERGE (a)-[:FOREIGN_KEY {column: $col, ref_column: $ref_col}]->(b)",
                        src=table_name, dst=ref_table, col=col, ref_col=ref_col or "",
                    )

        # ---- 3. Business Rule nodes + USES_COLUMN edges ----
        print("Ingesting Business Rules...")
        for rule in BUSINESS_RULES:
            session.run(
                "MERGE (r:BusinessRule {name: $name, logic: $logic})",
                name=rule["name"], logic=rule["logic"],
            )
            for col_name, table_name in rule["uses_columns"]:
                session.run(
                    "MATCH (r:BusinessRule {name: $rule}) "
                    "MATCH (c:Column {name: $col, table: $tbl}) "
                    "MERGE (r)-[:USES_COLUMN]->(c)",
                    rule=rule["name"], col=col_name, tbl=table_name,
                )

        # ---- 4. Metric nodes + DEFINED_AS edges ----
        print("Ingesting Metrics...")
        for metric in METRICS:
            session.run(
                "MERGE (m:Metric {name: $name})", name=metric["name"],
            )
            session.run(
                "MATCH (m:Metric {name: $metric}) "
                "MATCH (r:BusinessRule {name: $rule}) "
                "MERGE (m)-[:DEFINED_AS]->(r)",
                metric=metric["name"], rule=metric["depends_on_rule"],
            )

    driver.close()
    print("\n🎉 Heterogeneous Knowledge Graph fully ingested into Neo4j!")


if __name__ == "__main__":
    ingest_schema_into_neo4j()