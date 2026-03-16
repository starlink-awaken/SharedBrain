import os
import sqlite3
import pytest
import json
import time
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
    fact_id = graph.add_fact("Subject", "Predicate", "Object")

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

def test_fact_graph_diff_and_sync(tmp_path):
    db_a = str(tmp_path / "node_a.db")
    db_b = str(tmp_path / "node_b.db")

    graph_a = FactGraph(db_path=db_a)
    graph_b = FactGraph(db_path=db_b)

    # 1. Node A adds facts
    os.environ["BOS_NODE_ID"] = "node-a"
    graph_a.add_fact("Alice", "is", "Architect")
    graph_a.add_fact("Bob", "is", "Builder")

    # 2. Get diff from Node A
    # Use a 0.0 timestamp to only rely on lamport clock for now
    diff = graph_a.get_diff({"since_timestamp": 0.0, "since_lamport": 0})
    assert diff["count"] == 2

    # 3. Apply diff to Node B
    res = graph_b.apply_sync({"facts": diff["facts"]})
    assert res["applied_count"] == 2

    # 4. Verify Node B has the facts
    results = graph_b.query()
    assert len(results) == 2
    assert any(f["sub"] == "Alice" for f in results)
    assert any(f["sub"] == "Bob" for f in results)

    # Capture current timestamp for incremental sync
    current_ts = diff["current_timestamp"]

    # 5. Incremental sync
    time.sleep(0.1) # Ensure timestamp increases
    graph_a.add_fact("Charlie", "is", "Coder")

    # Get facts since previous max timestamp AND max lamport
    inc_diff = graph_a.get_diff({"since_timestamp": current_ts, "since_lamport": 2})
    assert inc_diff["count"] == 1
    assert inc_diff["facts"][0]["sub"] == "Charlie"

@pytest.mark.asyncio
async def test_fact_graph_digest(tmp_path):
    db_file = str(tmp_path / "digest_test.db")
    graph = FactGraph(db_path=db_file)
    
    # 1. Add some facts
    graph.add_fact("X", "is", "Y")
    graph.add_fact("A", "is", "B")
    
    # 2. Wait for background embedding update (simulated)
    # In unit tests, we can just call it directly to avoid thread race
    graph._update_embeddings_background(["X", "A"])
    
    # 3. Get digest
    digest = graph.get_knowledge_digest()
    assert digest["status"] == "success"
    assert digest["stats"]["total_count"] == 2
    
    # Fingerprint should be present
    assert "fingerprint" in digest

def test_fact_graph_comprehensive_resolution(tmp_path):
    db_file = str(tmp_path / "resolution_test.db")
    graph = FactGraph(db_path=db_file)
    
    # 1. Add initial fact
    os.environ["BOS_NODE_ID"] = "node-low"
    graph.add_fact("Project", "status", "Alpha", {"importance": 1.0, "lamport_clock": 1})
    
    # 2. Conflict: Higher Importance wins
    graph.add_facts([
        ("Project", "status", "Alpha", {"importance": 2.0, "lamport_clock": 1, "source_node_id": "node-high"})
    ], _remote_sync=True)
    
    res = graph.query(sub="Project")
    assert res[0]["importance"] == 2.0
    assert res[0]["source_node_id"] == "node-high"
    
    # 3. Conflict: Higher Lamport wins
    graph.add_facts([
        ("Project", "status", "Alpha", {"importance": 1.0, "lamport_clock": 5, "source_node_id": "node-future"})
    ], _remote_sync=True)
    
    res = graph.query(sub="Project")
    assert res[0]["lamport_clock"] == 5
    assert res[0]["source_node_id"] == "node-future"

def test_fact_graph_privacy_filter(tmp_path):
    db_file = str(tmp_path / "privacy_test.db")
    graph = FactGraph(db_path=db_file)
    
    # 1. Add a global fact
    graph.add_fact("Global", "is", "Public", {"visibility": "global"})
    
    # 2. Add a local fact
    graph.add_fact("Secret", "is", "Private", {"visibility": "local"})
    
    # 3. Get diff
    diff = graph.get_diff({"since_lamport": 0})
    
    # 4. Verify only global fact is returned
    assert diff["count"] == 1
    assert diff["facts"][0]["sub"] == "Global"
    assert not any(f["sub"] == "Secret" for f in diff["facts"])
