"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Import hygiene guardrails for selected bin example scripts.
Tags:
  - tests
  - unit
  - bin
  - examples
  - import-hygiene
Authority: bin/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_run_swarm_demo_uses_canonical_bridge_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/run_swarm_demo.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import (" in source
    assert "import bos_agent_router_bridge" not in source


def test_run_active_avatar_demo_uses_canonical_runtime_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/run_active_avatar_demo.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Microkernel.mesh.discovery import CapabilityRegistry" in source
    assert "from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator" in source
    assert 'import_module("Z-Microkernel.organs.bos_agent_router_bridge")' not in source
    assert "from agent_orchestrator import ArterialOrchestrator" not in source


def test_nks_demo_uses_canonical_nks_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/nks_demo.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "spec_from_file_location" not in source
    assert 'sys.modules["nks"]' not in source
    assert "from organs.D_Memory.organs.nks.graph_store import (" in source
    assert "from organs.D_Memory.organs.nks.tree_sitter_extractor import (" in source
    assert "from organs.D_Gateway.organs.nks_mcp_bridge import NKSMCPBridge" in source
