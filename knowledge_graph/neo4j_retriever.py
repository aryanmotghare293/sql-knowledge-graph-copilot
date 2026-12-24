import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

def get_business_context_from_neo4j():
    """Queries Neo4j for all Metrics, Rules, and their associated Columns/Tables."""
    uri = os.getenv("NEO4J_URI", "bolt://host.docker.internal:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "copilot123")
    
    driver = GraphDatabase.driver(uri, auth=(user, password))
    
    with driver.session() as session:
        # The exact multi-hop query we just verified!
        query = """
        MATCH (m:Metric)-[:DEFINED_AS]->(r:BusinessRule)-[:USES_COLUMN]->(c:Column)<-[:HAS_COLUMN]-(t:Table)
        RETURN m.name AS metric, r.name AS rule_name, r.logic AS logic, c.name AS column, t.name AS table
        """
        results = session.run(query)
        
        context_text = "### BUSINESS METRICS & RULES (From Knowledge Graph)\n\n"
        
        # Group results by Metric for cleaner LLM consumption
        metrics = {}
        for record in results:
            metric_name = record["metric"]
            if metric_name not in metrics:
                metrics[metric_name] = {
                    "rule": record["rule_name"],
                    "logic": record["logic"],
                    "columns": []
                }
            col_info = f"{record['table']}.{record['column']}"
            if col_info not in metrics[metric_name]["columns"]:
                metrics[metric_name]["columns"].append(col_info)
                
        # Format into a readable block
        for metric_name, data in metrics.items():
            context_text += f"**Metric:** {metric_name}\n"
            context_text += f"  - **Rule:** {data['rule']}\n"
            context_text += f"  - **Logic:** {data['logic']}\n"
            context_text += f"  - **Required Columns:** {', '.join(data['columns'])}\n\n"
            
    driver.close()
    return context_text