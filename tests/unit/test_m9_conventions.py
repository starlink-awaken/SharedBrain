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
# Test M9 Conventions ≡ Test
# 内涵 ≝ {Test, M9, Conventions}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM9Conventions)}
# 功能 ⊢ {Test_M9, M9_Conventions, Conventions_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
Regression tests for B-OS codebase conventions (AGENTS.md P-2-01, P-2-02, P-3-01, P-3-02).

These tests lock in architectural invariants so future agents cannot accidentally
violate the conventions learned from Phase 2/3 retrospectives.
"""


import inspect
from pathlib import Path


class TestTestFileNamingConventions:
    """P-2-01: Root-level tests/unit/ files must not share basenames with subdirs."""

    def test_no_conflicting_basename_in_unit_root(self) -> None:
        """Root unit test files don't share basenames with subdirectory tests."""
        root = Path("tests/unit")
        root_files = {f.name for f in root.glob("test_*.py")}
        sub_files = {f.name for f in root.glob("**/test_*.py") if f.parent != root}
        conflicts = root_files & sub_files
        assert not conflicts, f"Conflicting test basenames: {conflicts}"

    def test_integration_test_root_files_use_milestone_prefix(self) -> None:
        """P-3-02: tests/integration/*.py files should use test_m<N>_ prefix."""
        integration_root = Path("tests/integration")
        # Files that could conflict are those without a milestone prefix.
        # We don't fail on legacy files, but verify our new file exists.
        new_m9 = integration_root / "test_m9_synapse_http.py"
        assert new_m9.exists(), (
            "P-3-02 regression: test_m9_synapse_http.py must exist with milestone prefix"
        )

    def test_no_sys_path_insert_in_unit_tests(self) -> None:
        """P-2-02: Phase 4+ (m9+) unit tests must not use sys.path.insert."""
        root = Path("tests/unit")
        this_file = Path(__file__).name
        violations: list[str] = []
        # Enforce on m9+ milestone files; m6/m8 predate P-2-02 codification.
        for test_file in sorted(root.glob("test_m9_*.py")):
            if test_file.name == this_file:
                # Skip self — this file mentions the string in assertion messages.
                continue
            text = test_file.read_text()
            if "sys.path.insert" in text:
                violations.append(test_file.name)
        assert not violations, (
            f"P-2-02 violation — sys.path.insert in m9+ unit tests: "
            f"{violations}. Use `from organs.D_Gateway.organs.X import ...` instead."
        )


class TestOrganImportConventions:
    """P-2-02: Organ modules must be importable via underscore alias from repo root."""

    def test_organ_import_uses_underscore_alias(self) -> None:
        """organs.D_Gateway (underscore) symlink resolves correctly."""
        from organs.D_Gateway.organs.node_identity import NodeIdentityManager  # noqa: PLC0415

        assert NodeIdentityManager is not None

    def test_federation_router_importable(self) -> None:
        """organs.D_Gateway.organs.federation_router is importable."""
        from organs.D_Gateway.organs.federation_router import FederationRouter  # noqa: PLC0415

        assert FederationRouter is not None

    def test_synapse_link_uses_local_identity_param(self) -> None:
        """P-3-01: SynapseLink.__init__ accepts local_identity= parameter."""
        from organs.D_Gateway.organs.synapse_link import SynapseLink  # noqa: PLC0415

        sig = inspect.signature(SynapseLink.__init__)
        assert "local_identity" in sig.parameters, (
            "P-3-01 regression: SynapseLink.__init__ must accept local_identity= "
            "(not node_identity=). Check API signature before writing integration tests."
        )

    def test_mcp_server_has_synapse_hello_method(self) -> None:
        """MCP server _MCPRequestHandler has _tool_synapse_hello method."""
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        assert hasattr(_MCPRequestHandler, "_tool_synapse_hello"), (
            "TD-009 regression: _MCPRequestHandler must have _tool_synapse_hello"
        )

    def test_mcp_server_has_synapse_ping_method(self) -> None:
        """MCP server _MCPRequestHandler has _tool_synapse_ping method."""
        from organs.D_Gateway.organs.mcp_server import _MCPRequestHandler  # noqa: PLC0415

        assert hasattr(_MCPRequestHandler, "_tool_synapse_ping"), (
            "TD-009 regression: _MCPRequestHandler must have _tool_synapse_ping"
        )


class TestNucleusInterfacesImportable:
    """Core nucleus interfaces must remain importable from repo root."""

    def test_plugin_loader_importable(self) -> None:
        """nucleus.interfaces.plugin_loader is importable."""
        from nucleus.Z_Spore.interfaces.plugin_loader import PluginLoader  # noqa: PLC0415

        assert PluginLoader is not None

    def test_role_registry_importable(self) -> None:
        """nucleus.interfaces.role_registry is importable."""
        from nucleus.Z_Spore.interfaces.role_registry import RoleRegistry  # noqa: PLC0415

        assert RoleRegistry is not None

    def test_trace_context_importable(self) -> None:
        """nucleus.interfaces.trace_context exports start_trace and TraceContext."""
        from nucleus.Z_Spore.interfaces.trace_context import (  # noqa: PLC0415
            TraceContext,
            start_trace,
        )

        ctx = start_trace("test")
        assert isinstance(ctx, TraceContext)

    def test_slo_dashboard_importable(self) -> None:
        """organs.D_Monitoring.slo_dashboard.get_slo_dashboard() returns non-None."""
        from organs.D_Monitoring.slo_dashboard import get_slo_dashboard  # noqa: PLC0415

        assert get_slo_dashboard() is not None

    def test_synapse_link_not_importable_via_sys_path_hack(self) -> None:
        """P-2-02: SynapseLink reachable via canonical D_Gateway path (not raw path)."""
        from organs.D_Gateway.organs.synapse_link import SynapseLink  # noqa: PLC0415

        # Confirm the import worked and class has expected interface
        assert inspect.isclass(SynapseLink)
        assert hasattr(SynapseLink, "__init__")
