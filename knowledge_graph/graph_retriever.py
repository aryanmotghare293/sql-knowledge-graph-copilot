
import json
import re
from pathlib import Path

import networkx as nx


BASE_DIR = Path(__file__).resolve().parent.parent
GRAPH_FILE = BASE_DIR / "outputs" / "schema_graph.json"


# Connect natural-language concepts to database tables.

TABLE_KEYWORDS = {
    "business_owners": [
        "owner", "owners", "business owner",
        "business owners", "proprietor"
    ],

    "businesses": [
        "business", "businesses", "company",
        "companies", "shop", "salon"
    ],

    "bookings": [
        "booking", "bookings", "appointment",
        "appointments", "reservation", "completed booking"
    ],

    "payments": [
        "revenue", "payment", "payments",
        "income", "earnings", "turnover",
        "sales", "transaction", "transactions",
        "money", "amount", "collection",
        "collections", "successful transaction"
    ],

    "customers": [
        "customer", "customers", "client",
        "clients", "buyer", "buyers"
    ],

    "employees": [
        "employee", "employees", "staff",
        "worker", "workers", "team"
    ],

    "services": [
        "service", "services", "treatment",
        "treatments"
    ],

    "availability": [
        "availability", "available",
        "schedule", "schedules", "working hours"
    ],

    "locations": [
        "location", "locations", "city",
        "cities", "state", "address"
    ],

    "reviews": [
        "review", "reviews", "rating",
        "ratings", "feedback", "satisfaction"
    ],
}



def load_knowledge_graph():
    """Load the saved NetworkX graph."""

    if not GRAPH_FILE.exists():
        raise FileNotFoundError(
            f"Graph file not found: {GRAPH_FILE}\n"
            "Run graph_builder.py first."
        )

    with open(GRAPH_FILE, "r", encoding="utf-8") as file:
        graph_data = json.load(file)

    directed_graph = nx.node_link_graph(
        graph_data,
        directed=True,
        edges="edges"
    )

    return directed_graph


def identify_relevant_tables(question):
    """Find database tables using question keywords."""

    question = question.lower()
    matched_tables = []

    for table, keywords in TABLE_KEYWORDS.items():

        for keyword in keywords:
            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, question):
                matched_tables.append(table)
                break

    return matched_tables


def retrieve_relationship_paths(graph, tables):
    """
    Find shortest relationship paths connecting
    the selected tables.
    """

    undirected_graph = graph.to_undirected()

    if len(tables) < 2:
        return [], tables

    selected_nodes = set(tables)
    relationships = []

    for i in range(len(tables)):
        for j in range(i + 1, len(tables)):

            source = tables[i]
            target = tables[j]

            try:
                path = nx.shortest_path(
                    undirected_graph,
                    source=source,
                    target=target
                )

                selected_nodes.update(path)

                for k in range(len(path) - 1):
                    child = path[k]
                    parent = path[k + 1]

                    # Recover the original FK edge direction.
                    if graph.has_edge(child, parent):
                        edge_data = graph.get_edge_data(
                            child, parent
                        )
                        relationship = {
                            "from": child,
                            "to": parent,
                            **edge_data
                        }

                    else:
                        edge_data = graph.get_edge_data(
                            parent, child
                        )
                        relationship = {
                            "from": parent,
                            "to": child,
                            **edge_data
                        }

                    if relationship not in relationships:
                        relationships.append(relationship)

            except nx.NetworkXNoPath:
                continue

    return relationships, list(selected_nodes)


def build_retrieval_context(question):
    business_rules = []

    question_lower = question.lower()

    if any(word in question_lower for word in [
    "revenue", "income", "earnings",
    "turnover", "sales", "collection",
    "money"
    ]):
        business_rules.append({
        "rule": "Revenue calculation",
        "instruction": (
            "Use payments.amount and filter "
            "payment_status = 'paid'. "
            "Use SUM(payments.amount) for gross "
            "successful-payment amount."
        )
    })

    if any(word in question_lower for word in [
    "completed booking", "completed bookings"
    ]):
       business_rules.append({
        "rule": "Completed bookings",
        "instruction": (
            "Filter bookings.booking_status = 'completed'."
        )
    })
    """Main retrieval function."""
    

    graph = load_knowledge_graph()

    matched_tables = identify_relevant_tables(question)

    if not matched_tables:
        return {
            "question": question,
            "matched_tables": [],
            "selected_tables": [],
            "relationships": [],
            "message": "No relevant tables identified."
            
        }

    relationships, selected_tables = (
        retrieve_relationship_paths(graph, matched_tables)
    )

    return {
        "question": question,
        "matched_tables": matched_tables,
        "selected_tables": sorted(selected_tables),
        "relationships": relationships,
        "business_rules": business_rules
    }



def display_retrieval_result(result):

    print("\n" + "=" * 55)
    print("KNOWLEDGE GRAPH RETRIEVAL RESULT")
    print("=" * 55)

    print("\nUser Question:")
    print(result["question"])

    print("\nMatched Tables:")
    for table in result["matched_tables"]:
        print(" -", table)

    print("\nSelected Tables:")
    for table in result["selected_tables"]:
        print(" -", table)

    print("\nRelationship Paths:")
    for relation in result["relationships"]:
        print(
            f'{relation["from"]} -> {relation["to"]} '
            f'({relation.get("foreign_key", "")})'
        )

    print("\nBusiness Rules:")

    rules = result.get("business_rules", [])

    if rules:
        for index, rule in enumerate(rules, start=1):
            print(f"\n{index}. {rule['rule']}")
            print("   ", rule["instruction"])
    else:
        print("No business rules identified.")

    print("\n" + "=" * 55)



if __name__ == "__main__":

    question = (
        "Which business owner generated the highest revenue?"
    )

    result = build_retrieval_context(question)

    display_retrieval_result(result)
