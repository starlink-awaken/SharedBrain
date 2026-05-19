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
# Test Node Identity Contract ≡ Test
# 内涵 ≝ {Test, Node, Identity, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNodeIdentityContract)}
# 功能 ⊢ {Test_Node, Node_Identity, Identity_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.possession import PossessionSession
from nucleus.Z_Spore.interfaces.worker_context import WorkerContext, WorkerIdentity


def test_worker_context_to_node_identity_exposes_minimum_surface():
    """WorkerContext should project into a shared node-identity surface."""

    ctx = WorkerContext(
        worker_id="worker-alpha",
        role_id="coder",
        task_id="task-1",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="medium",
        governance_scope="work-hive",
    )

    identity = ctx.to_node_identity()

    assert identity.node_id == "worker-alpha"
    assert identity.role_id == "coder"
    assert identity.owner_id == "@Prime"
    assert identity.parent_node_id == "cockpit-root"
    assert identity.run_mode == "collective"
    assert identity.risk_tier == "medium"
    assert identity.governance_scope == "work-hive"


def test_worker_identity_from_env_reads_extended_identity_fields(monkeypatch):
    """WorkerIdentity.from_env should understand governance-oriented identity vars."""

    monkeypatch.setenv("BOS_WORKER_ID", "worker-env")
    monkeypatch.setenv("BOS_ROLE_ID", "architect")
    monkeypatch.setenv("BOS_TASK_ID", "task-env")
    monkeypatch.setenv("BOS_SESSION_ID", "sess-env")
    monkeypatch.setenv("BOS_SOUL_PATH", "/tmp/docs/archive/root_cleanup_20260428/SOUL.md")
    monkeypatch.setenv("BOS_OWNER_ID", "@Prime")
    monkeypatch.setenv("BOS_PARENT_NODE_ID", "root-cockpit")
    monkeypatch.setenv("BOS_RUN_MODE", "collective")
    monkeypatch.setenv("BOS_RISK_TIER", "high")
    monkeypatch.setenv("BOS_GOVERNANCE_SCOPE", "family-hive")

    identity = WorkerIdentity.from_env()

    assert identity.owner_id == "@Prime"
    assert identity.parent_node_id == "root-cockpit"
    assert identity.run_mode == "collective"
    assert identity.risk_tier == "high"
    assert identity.governance_scope == "family-hive"


def test_possession_session_to_node_identity_uses_soul_identity_metadata():
    """PossessionSession should expose the same minimum node-identity surface."""

    session = PossessionSession(
        session_id="sess-123",
        role_id="digital-twin",
        soul_data={
            "identity": {
                "role_id": "digital-twin",
                "owner": "@Prime",
                "node_id": "laowang-twin",
                "parent_node_id": "prime-root",
                "risk_tier": "high",
                "governance_scope": "cockpit",
            }
        },
    )

    identity = session.to_node_identity()

    assert identity.node_id == "laowang-twin"
    assert identity.role_id == "digital-twin"
    assert identity.owner_id == "@Prime"
    assert identity.parent_node_id == "prime-root"
    assert identity.session_id == "sess-123"
    assert identity.run_mode == "possession"
    assert identity.risk_tier == "high"
    assert identity.governance_scope == "cockpit"


def test_possession_role_context_includes_shared_node_identity_surface():
    """role_context should carry the same governance metadata used by workers."""

    session = PossessionSession(
        session_id="sess-ctx",
        role_id="household-steward",
        soul_data={
            "identity": {
                "role_id": "household-steward",
                "owner": "@Prime",
                "node_id": "steward-node",
                "parent_node_id": "family-root",
                "risk_tier": "medium",
                "governance_scope": "family-hive",
            }
        },
    )

    ctx = session.role_context()

    assert ctx["node_id"] == "steward-node"
    assert ctx["owner_id"] == "@Prime"
    assert ctx["parent_node_id"] == "family-root"
    assert ctx["run_mode"] == "possession"
    assert ctx["risk_tier"] == "medium"
    assert ctx["governance_scope"] == "family-hive"
