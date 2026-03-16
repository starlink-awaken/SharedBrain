import os
import sqlite3

from organs.D_Memory.organs.fact_graph import FactGraph


def test_fact_graph_schema_extension(tmp_path):
    db_file = str(tmp_path / "test_fact_graph.db")
    graph = FactGraph(db_path=db_file)

    # Check if new columns exist
    with sqlite3.connect(db_file) as conn:
        cursor = conn.execute("PRAGMA table_info(fact_triples)")
        columns = {row[1] for row in cursor.fetchall()}
        assert "lamport_clock" in columns
        assert "source_node_id" in columns

    # Test adding a fact and verifying data
    os.environ["BOS_NODE_ID"] = "test-node-001"
    graph.add_fact("Subject", "Predicate", "Object")

    results = graph.query(sub="Subject")
    assert len(results) == 1
    fact = results[0]
    assert fact["lamport_clock"] == 1
    assert fact["source_node_id"] == "test-node-001"

    # Test incrementing lamport clock
    graph.add_fact("Subject", "Predicate", "Object", {"updated": True})
    results = graph.query(sub="Subject")
    fact = results[0]
    assert fact["lamport_clock"] == 2
    assert json.loads(fact["metadata"])["updated"] is True

import json
