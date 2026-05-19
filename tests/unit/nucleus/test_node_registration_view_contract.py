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
# Test Node Registration View Contract ≡ Test
# 内涵 ≝ {Test, Node, Registration, View, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNodeRegistrationViewContract)}
# 功能 ⊢ {Test_Node, Node_Registration, Registration_Init}
# =============================================================================


import pytest

# D-Extension Phase 3: plugin_base not yet implemented
# extension_interface.py imports from plugin_base which doesn't exist yet
try:
    from organs.D_Extension.organs.core.extension_interface import ExtensionManifest
except ImportError:
    pytest.skip("ExtensionManifest not available (D-Extension Phase 3 incomplete)", allow_module_level=True)

from nucleus.Z_Spore.interfaces.external_onboarding import ExternalAgentOnboarding
from nucleus.Z_Spore.interfaces.node_registration_view import NodeRegistrationView
from nucleus.Z_Spore.interfaces.worker_context import WorkerContext


def test_node_registration_view_from_runtime_projection_normalizes_possession_surface():
    """Possession runtime projection should map into the normalized registration view."""

    projection = {
        "session_id": "sess-cockpit",
        "role_id": "digital-twin",
        "run_mode": "possession",
        "hive_id": "personal-hive",
        "governance_scope": "cockpit",
        "sovereignty_level": "root-delegated",
        "control_plane": "cockpit",
        "controller_session_id": "sess-cockpit",
        "controller_node_id": "laowang-cockpit",
        "template_id": "digital_twin_v1",
        "template_version": "1.0.0",
        "source_type": "possession_runtime_projection",
        "status": "POSSESSED",
        "node_identity": {
            "node_id": "laowang-cockpit",
            "role_id": "digital-twin",
            "owner_id": "@Prime",
            "parent_node_id": "root",
            "risk_tier": "high",
        },
        "role_context": {
            "role_id": "digital-twin",
            "tool_permissions": ["calendar.read"],
            "memory_mounts": ["root:personal"],
        },
    }

    view = NodeRegistrationView.from_runtime_projection(projection)

    assert view.node_id == "laowang-cockpit"
    assert view.role_id == "digital-twin"
    assert view.owner_id == "@Prime"
    assert view.hive_id == "personal-hive"
    assert view.control_plane == "cockpit"
    assert view.controller_node_id == "laowang-cockpit"
    assert view.template_id == "digital_twin_v1"
    assert view.status == "POSSESSED"


def test_worker_onboarding_and_extension_project_to_compatible_registration_views():
    """Worker, onboarding, and extension carriers should expose the same read-model shape."""

    worker = WorkerContext(
        worker_id="worker-1",
        role_id="work-assistant",
        task_id="task-1",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        governance_scope="work-hive",
        sovereignty_level="domain",
        tool_permissions=["search"],
        memory_mounts=["domain:work"],
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-root",
        template_id="work_assistant_v1",
        template_version="1.0.0",
    )
    onboarding = ExternalAgentOnboarding(
        channel="agent_cli",
        target="agent.cli.work",
        worker_id="worker-1",
        role_id="work-assistant",
        task_id="task-1",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        governance_scope="work-hive",
        sovereignty_level="domain",
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-root",
        template_id="work_assistant_v1",
        template_version="1.0.0",
        bootstrap_payload={
            "tool_permissions": ["search"],
            "memory_mounts": ["domain:work"],
        },
    )
    manifest = ExtensionManifest(
        extension_id="worker-1",
        version="1.0.0",
        name="Work Assistant",
        description="Collective extension",
        author="Test",
        capabilities=["search"],
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        governance_scope="work-hive",
        sovereignty_level="domain",
        tool_permissions=["search"],
        memory_mounts=["domain:work"],
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-root",
        template_id="work_assistant_v1",
        template_version="1.0.0",
    )

    worker_view = worker.to_node_registration_view().to_dict()
    onboarding_view = onboarding.to_node_registration_view().to_dict()
    manifest_view = manifest.to_node_registration_view().to_dict()

    for payload in (worker_view, onboarding_view, manifest_view):
        assert payload["node_id"] == "worker-1"
        assert payload["owner_id"] == "@Prime"
        assert payload["hive_id"] == "work-hive"
        assert payload["governance_scope"] == "work-hive"
        assert payload["sovereignty_level"] == "domain"
        assert payload["controller_session_id"] == "sess-cockpit"
        assert payload["template_id"] == "work_assistant_v1"
