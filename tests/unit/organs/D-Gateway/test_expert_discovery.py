from __future__ import annotations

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
# Test Expert Discovery ≡ Test
# 内涵 ≝ {Test, Expert, Discovery}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestExpertDiscovery)}
# 功能 ⊢ {Test_Expert, Expert_Discovery, Discovery_Init}
# =============================================================================



import sqlite3

import pytest

from organs.D_Gateway.organs.reputation_ledger import ReputationLedger


@pytest.fixture
def ledger(tmp_path):
    db_path = tmp_path / "expert_reputation.db"
    return ReputationLedger(db_path=str(db_path))

def test_assign_and_retrieve_expert_role(ledger):
    """Verify that nodes can be tagged with roles and retrieved."""
    node_id = "node-devil-1"

    # 1. Assign role
    ledger.update_score(node_id, delta=0.8, reason="Proven security skills")
    ledger.assign_role(node_id, "SecurityAudit")

    # 2. Retrieve experts
    experts = ledger.get_top_experts(role="SecurityAudit", count=1)

    assert len(experts) == 1
    assert experts[0]["node_id"] == node_id
    assert experts[0]["score"] == 0.8

def test_top_expert_ranking(ledger):
    """Verify that get_top_experts returns nodes sorted by score."""
    ledger.update_score("node-low", delta=0.5, reason="ok")
    ledger.assign_role("node-low", "SecurityAudit")

    ledger.update_score("node-high", delta=0.9, reason="great")
    ledger.assign_role("node-high", "SecurityAudit")

    experts = ledger.get_top_experts(role="SecurityAudit", count=5)

    assert len(experts) == 2
    assert experts[0]["node_id"] == "node-high"
    assert experts[1]["node_id"] == "node-low"


def test_assign_role_migrates_legacy_database_schema(tmp_path):
    db_path = tmp_path / "legacy_expert_reputation.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE node_reputation (
                node_id TEXT PRIMARY KEY,
                score REAL DEFAULT 0.0,
                last_action TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            "INSERT INTO node_reputation (node_id, score, last_action) VALUES (?, ?, ?)",
            ("node-legacy", 0.6, "legacy row"),
        )
        conn.commit()

    ledger = ReputationLedger(db_path=str(db_path))

    assert ledger.assign_role("node-legacy", "SecurityAudit") is True
    experts = ledger.get_top_experts(role="SecurityAudit", count=1)

    assert len(experts) == 1
    assert experts[0]["node_id"] == "node-legacy"
    assert experts[0]["score"] == 0.6
