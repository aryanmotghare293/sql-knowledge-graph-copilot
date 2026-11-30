
import json
from pathlib import Path

import networkx as nx


BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_FILE = BASE_DIR / "outputs" / "database_schema.md"
GRAPH_FILE = BASE_DIR / "outputs" / "schema_graph.json"


# Foreign-key relationships extracted from your database schema
RELATIONSHIPS = [
    ("availability", "employees", "employee_id"),
    ("bookings", "businesses", "business_id"),
    ("bookings", "customers", "customer_id"),
    ("bookings", "employees", "employee_id"),
    ("bookings", "services", "service_id"),
    ("businesses", "business_owners", "owner_id"),
    ("employees", "businesses", "business_id"),
    ("locations", "businesses", "business_id"),
    ("payments", "bookings", "booking_id"),
    ("reviews", "bookings", "booking_id"),
    ("reviews", "businesses", "business_id"),
    ("reviews", "customers", "customer_id"),
    ("services", "businesses", "business_id"),
]


def build_knowledge_graph():
    graph = nx.DiGraph()

    tables = [
        "availability",
        "bookings",
        "business_owners",
        "businesses",
        "customers",
        "employees",
        "locations",
        "payments",
        "reviews",
        "services",
    ]

    # Add database tables as graph nodes
    for table in tables:
        graph.add_node(
            table,
            node_type="table",
            label=table
        )

    # Add foreign-key relationships as directed edges
    for child, parent, foreign_key in RELATIONSHIPS:
        graph.add_edge(
            child,
            parent,
            relationship="FOREIGN KEY",
            foreign_key=foreign_key
        )

    # Save graph as JSON
    GRAPH_FILE.parent.mkdir(parents=True, exist_ok=True)

    graph_data = nx.node_link_data(graph, edges="edges")

    with open(GRAPH_FILE, "w", encoding="utf-8") as file:
        json.dump(graph_data, file, indent=4)

    print("Knowledge graph created successfully!")
    print("Tables:", graph.number_of_nodes())
    print("Relationships:", graph.number_of_edges())
    print("Saved to:", GRAPH_FILE)

    return graph


if __name__ == "__main__":
    build_knowledge_graph()
