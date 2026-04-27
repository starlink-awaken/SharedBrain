import pytest
import os
import json
from pathlib import Path
from organs.D_Memory.organs.fact_graph import FactGraph

@pytest.fixture
def mock_fg(tmp_path):
    db_path = str(tmp_path / "test_fact_graph.db")
    return FactGraph(db_path=db_path)

def test_inject_longevity_facts(mock_fg):
    json_data = {
        "facts": [
            {"topic": "TestTopic", "content": "TestContent"}
        ],
        "source": "TestSearch"
    }
    
    for fact in json_data["facts"]:
        mock_fg.add_fact(fact["topic"], "is_test", fact["content"], metadata={"source": json_data["source"]})
    
    results = mock_fg.query(sub="TestTopic")
    assert len(results) == 1
    assert results[0]["obj"] == "TestContent"
