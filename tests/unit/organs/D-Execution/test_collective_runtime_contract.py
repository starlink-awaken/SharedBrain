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
# Test Collective Runtime Contract ≡ Test
# 内涵 ≝ {Test, Collective, Runtime, Contract}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCollectiveRuntimeContract)}
# 功能 ⊢ {Test_Collective, Collective_Runtime, Runtime_Init}
# =============================================================================


# D-Extension Phase 3: extension_interface and extension_manager not implemented
import pytest

pytest.skip("D-Extension Phase 3 incomplete: extension_interface depends on missing plugin_base", allow_module_level=True)

from pathlib import Path

from nucleus.Z_Microkernel.organs.domain_capability_catalog import DomainCapabilityCatalog
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerContext,
    read_worker_context,
    write_worker_context,
)
from organs.D_Execution.organs.extension_interface import ExtensionManifest, UnifiedExtension
from organs.D_Execution.organs.extension_manager import (
    ExtensionSource,
    ExtensionState,
    InstalledExtension,
)


def test_worker_context_roundtrip_preserves_collective_runtime_metadata(tmp_path):
    """WorkerContext should persist governance metadata used by collective runtime."""

    ctx = WorkerContext(
        worker_id="worker-collective",
        role_id="researcher",
        task_id="task-collective",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        sovereignty_level="domain",
        governance_status="DEGRADED",
        governance_history=[
            {
                "action": "DOWNGRADE",
                "actor_id": "governance-core",
                "reason": "safe mode",
            }
        ],
        assembly_id="researcher:1.0.0:worker-collective:task-collective",
        template_id="researcher",
        template_version="1.0.0",
        skill_bundle=["research", "synthesize"],
        persona_profile={"tone": "precise"},
        escalation_target="cockpit-root",
        runtime_permissions={"approve": False},
        orchestration_goal="Draft governance plan",
        tool_permissions=["search", "write"],
        memory_mounts=["domain:work", "shared:org"],
    )

    path = tmp_path / ".bos_worker_context.json"
    write_worker_context(ctx, str(path))
    loaded = read_worker_context(str(path))

    assert loaded.tool_permissions == ["search", "write"]
    assert loaded.memory_mounts == ["domain:work", "shared:org"]
    assert loaded.run_mode == "collective"
    assert loaded.hive_id == "work-hive"
    assert loaded.sovereignty_level == "domain"
    assert loaded.governance_status == "DEGRADED"
    assert loaded.template_id == "researcher"
    assert loaded.skill_bundle == ["research", "synthesize"]
    assert loaded.governance_history == [
        {
            "action": "DOWNGRADE",
            "actor_id": "governance-core",
            "reason": "safe mode",
        }
    ]
    assert loaded.orchestration_goal == "Draft governance plan"
    assert loaded.to_hive_node().lineage["template_id"] == "researcher"


def test_extension_manifest_supports_collective_runtime_metadata():
    """ExtensionManifest should carry governance metadata for orchestration."""

    manifest = ExtensionManifest(
        extension_id="collective-ext",
        version="1.0.0",
        name="Collective Extension",
        description="Collective runtime aware extension",
        author="Test",
        capabilities=["analyze"],
        owner_id="@Prime",
        parent_node_id="work-hive-root",
        hive_id="work-hive",
        run_mode="collective",
        risk_tier="medium",
        governance_scope="work-hive",
        sovereignty_level="domain",
        tool_permissions=["search", "report"],
        memory_mounts=["domain:work"],
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-root",
        template_id="collective-ext",
        template_version="1.0.0",
    )

    assert manifest.owner_id == "@Prime"
    assert manifest.hive_id == "work-hive"
    assert manifest.run_mode == "collective"
    assert manifest.sovereignty_level == "domain"
    assert manifest.tool_permissions == ["search", "report"]
    assert manifest.to_node_registration_view().controller_session_id == "sess-cockpit"


def test_unified_extension_manifest_defaults_collective_runtime_surface():
    """UnifiedExtension should expose a normalized collective runtime manifest."""

    class TestExtension(UnifiedExtension):
        extension_id = "collective-test"
        extension_version = "1.0.0"
        extension_tags = ["analysis"]
        collective_owner_id = "@Prime"
        collective_parent_node_id = "root-work"
        collective_hive_id = "work-hive"
        collective_risk_tier = "medium"
        collective_governance_scope = "work-hive"
        collective_sovereignty_level = "domain"
        collective_tool_permissions = ["search", "summarize"]
        collective_memory_mounts = ["domain:work", "shared:org"]

        def handle_task(self, envelope):
            return {"status": "SUCCESS"}

    manifest = TestExtension().get_manifest()

    assert manifest.owner_id == "@Prime"
    assert manifest.parent_node_id == "root-work"
    assert manifest.hive_id == "work-hive"
    assert manifest.run_mode == "collective"
    assert manifest.sovereignty_level == "domain"
    assert manifest.tool_permissions == ["search", "summarize"]
    assert manifest.memory_mounts == ["domain:work", "shared:org"]


def test_domain_capability_catalog_preserves_collective_runtime_metadata(tmp_path):
    """Capability catalog should preserve governance metadata for discovery."""

    catalog = DomainCapabilityCatalog(db_path=str(tmp_path / "catalog.db"))
    catalog.register_extension(
        extension_id="collective-record",
        domain="D-Execution",
        extension_type="unified_extension",
        capabilities=["analysis"],
        endpoint="bos://execution/extension/collective-record",
        metadata={
            "owner_id": "@Prime",
            "parent_node_id": "root-work",
            "hive_id": "work-hive",
            "run_mode": "collective",
            "risk_tier": "high",
            "governance_scope": "work-hive",
            "sovereignty_level": "domain",
            "tool_permissions": ["search"],
            "memory_mounts": ["domain:work"],
            "control_plane": "cockpit",
            "controller_session_id": "sess-cockpit",
            "controller_node_id": "cockpit-root",
            "template_id": "collective-record",
            "template_version": "1.0.0",
        },
    )

    record = catalog.get_extension("collective-record")

    assert record is not None
    assert record.metadata["owner_id"] == "@Prime"
    assert record.metadata["run_mode"] == "collective"
    assert record.metadata["memory_mounts"] == ["domain:work"]
    assert record.governance_metadata == {
        "owner_id": "@Prime",
        "parent_node_id": "root-work",
        "hive_id": "work-hive",
        "run_mode": "collective",
        "risk_tier": "high",
        "governance_scope": "work-hive",
        "sovereignty_level": "domain",
        "tool_permissions": ["search"],
        "memory_mounts": ["domain:work"],
        "control_plane": "cockpit",
        "controller_session_id": "sess-cockpit",
        "controller_node_id": "cockpit-root",
        "template_id": "collective-record",
        "template_version": "1.0.0",
    }
    assert record.node_registration_metadata["node_id"] == "collective-record"
    assert record.node_registration_metadata["role_id"] == "collective-record"
    assert record.node_registration_metadata["domain"] == "D-Execution"
    assert record.node_registration_metadata["extension_type"] == "unified_extension"
    assert (
        record.node_registration_metadata["endpoint"]
        == "bos://execution/extension/collective-record"
    )
    assert record.node_registration_metadata["hive_id"] == "work-hive"
    assert record.node_registration_metadata["control_plane"] == "cockpit"
    assert record.node_registration_metadata["controller_session_id"] == "sess-cockpit"
    assert record.node_registration_metadata["template_version"] == "1.0.0"


def test_domain_capability_catalog_register_manifest_normalizes_node_registration(tmp_path):
    """Manifest registration should project a node-governance view into the catalog."""

    catalog = DomainCapabilityCatalog(db_path=str(tmp_path / "catalog.db"))
    manifest = ExtensionManifest(
        extension_id="collective-manifest",
        version="1.0.0",
        name="Collective Manifest",
        description="Collective runtime aware extension",
        author="Test",
        capabilities=["analysis"],
        endpoint="bos://execution/extension/collective-manifest",
        owner_id="@Prime",
        parent_node_id="work-root",
        hive_id="work-hive",
        run_mode="collective",
        risk_tier="medium",
        governance_scope="work-hive",
        sovereignty_level="domain",
        tool_permissions=["search", "report"],
        memory_mounts=["domain:work"],
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-root",
    )

    assert catalog.register_manifest(
        manifest,
        domain="D-Execution",
        extension_type="unified_extension",
        metadata={"description": manifest.description},
    )

    record = catalog.get_extension("collective-manifest")

    assert record is not None
    assert record.metadata["description"] == "Collective runtime aware extension"
    assert record.node_registration_metadata["node_id"] == "collective-manifest"
    assert record.node_registration_metadata["governance_scope"] == "work-hive"
    assert record.node_registration_metadata["sovereignty_level"] == "domain"
    assert record.node_registration_metadata["tool_permissions"] == ["search", "report"]
    assert record.node_registration_metadata["hive_id"] == "work-hive"
    assert record.node_registration_metadata["control_plane"] == "cockpit"


def test_installed_extension_supports_collective_runtime_metadata():
    """InstalledExtension should store collective runtime governance fields."""

    ext = InstalledExtension(
        id="collective-installed",
        name="Installed Collective",
        version="1.0.0",
        source=ExtensionSource.LOCAL,
        source_ref="local:test",
        state=ExtensionState.INSTALLED,
        install_path=Path("config/extensions/test"),
        owner_id="@Prime",
        parent_node_id="root-work",
        run_mode="collective",
        risk_tier="medium",
        governance_scope="work-hive",
        tool_permissions=["search"],
        memory_mounts=["domain:work"],
    )

    assert ext.owner_id == "@Prime"
    assert ext.run_mode == "collective"
    assert ext.tool_permissions == ["search"]
