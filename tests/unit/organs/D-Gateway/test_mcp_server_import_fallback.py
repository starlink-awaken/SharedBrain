from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Import-safety tests for the legacy FastMCP-based server module.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Mcp Server Import Fallback ≡ Test
# 内涵 ≝ {Test, Mcp, Server, Import, Fallback}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpServerImportFallback)}
# 功能 ⊢ {Test_Mcp, Mcp_Server, Server_Init}
# =============================================================================


import builtins
import importlib
import sys


def test_mcp_server_module_import_does_not_exit_when_mcp_dependency_missing(monkeypatch) -> None:
    """Optional MCP dependency absence must not abort test collection."""
    module_name = "organs.D_Gateway.mcp_server.server"
    original_import = builtins.__import__

    def guarded_import(
        name: str,
        globals: dict | None = None,
        locals: dict | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> object:
        if name.startswith("mcp"):
            raise ModuleNotFoundError("No module named 'mcp'")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    sys.modules.pop(module_name, None)

    module = importlib.import_module(module_name)

    assert hasattr(module, "governance_submit")
    assert hasattr(module, "mcp")
