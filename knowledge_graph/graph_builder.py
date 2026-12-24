"""Build a schema graph dynamically from database_metadata.json."""
import json
from pathlib import Path

import networkx as nx

BASE_DIR = Path(__file__).resolve().parent.parent
METADATA_FILE = BASE_DIR / "outputs" / "database_metadata.json"
GRAPH_FILE = BASE_DIR / "outputs" / "schema_graph.json"


def build_knowledge_graph(metadata_path=METADATA_FILE, graph_path=GRAPH_FILE):
    if not metadata_path.exists():
        raise FileNotFoundError(
            f"{metadata_path} not found. Run "
            "`python -m metadata.metadata_builder` first."
        )

    catalog = json.loads(metadata_path.read_text(encoding="utf-8"))
    graph = nx.DiGraph()
    tables = catalog.get("tables", {})

    for table_name, table in tables.items():
        graph.add_node(
            table_name,
            node_type="table",
            label=table_name,
            primary_key=table.get("primary_key", []),
            row_count=table.get("row_count"),
            columns=[column["name"] for column in table.get("columns", [])],
        )

    for relation in catalog.get("relationships", []):
        source = relation["from_table"]
        target = relation["to_table"]
        if source not in tables or target not in tables:
            continue
        graph.add_edge(
            source,
            target,
            relationship="FOREIGN KEY",
            foreign_key=relation.get("from_columns", []),
            referenced_columns=relation.get("to_columns", []),
            constraint_name=relation.get("constraint_name"),
        )

    graph_path.parent.mkdir(parents=True, exist_ok=True)
    graph_path.write_text(
        json.dumps(nx.node_link_data(graph, edges="edges"), indent=2),
        encoding="utf-8",
    )
    print(f"Knowledge graph created: {graph_path}")
    print(f"Tables: {graph.number_of_nodes()}")
    print(f"Relationships: {graph.number_of_edges()}")
    return graph


if __name__ == "__main__":
    build_knowledge_graph()
