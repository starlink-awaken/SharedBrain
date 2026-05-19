from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for HttpRPCRelay.
Tags:
  - tests
  - nucleus
  - rpc
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Http Rpc Relay ≡ Test
# 内涵 ≝ {Test, Http, Rpc, Relay}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHttpRpcRelay)}
# 功能 ⊢ {Test_Http, Http_Rpc, Rpc_Init}
# =============================================================================



import re
from pathlib import Path

from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import HttpRPCRelay

PROJECT_ROOT = Path(__file__).resolve().parents[6]


def test_http_rpc_relay_import_smoke() -> None:
    """HttpRPCRelay should remain importable via canonical package path."""
    assert HttpRPCRelay.__name__ == "HttpRPCRelay"


def test_http_rpc_relay_source_avoids_sys_path_hacks() -> None:
    """HttpRPCRelay must use package imports for async utilities."""
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/mesh/protocols/http_rpc_relay.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*from async_utils import run_sync$", source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.organs.async_utils import run_sync" in source
