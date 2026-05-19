"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Fact Injection ≡ Test
# 内涵 ≝ {Test, Fact, Injection}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFactInjection)}
# 功能 ⊢ {Test_Fact, Fact_Injection, Injection_Init}
# =============================================================================


import json
import subprocess
import sys
from pathlib import Path

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

ROOT = Path(__file__).resolve().parents[3]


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


def test_personal_ingest_workflow_entrypoint_executes_by_file_path(tmp_path) -> None:
    jsonld_path = tmp_path / "facts.json"
    db_path = tmp_path / "fact_graph.db"
    jsonld_path.write_text(
        json.dumps(
            {
                "facts": [
                    {
                        "topic": "Coffee",
                        "pred": "impact_on_mitochondria",
                        "content": "stabilizes mitochondrial DNA",
                        "metadata": {"source": "Journal of Longevity"},
                    }
                ]
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            "workflows/personal_ingest/ingest_to_factgraph.py",
            str(jsonld_path),
            str(db_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr or result.stdout
    payload = json.loads(result.stdout)
    assert payload["source"] == "facts.json"
    assert payload["injected"] == 1
    assert payload["skipped"] == 0
