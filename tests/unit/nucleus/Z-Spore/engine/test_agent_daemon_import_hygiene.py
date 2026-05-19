from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for AgentDaemonBase entrypoint.
Tags:
  - tests
  - nucleus
  - z-spore
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Agent Daemon Import Hygiene ≡ Test
# 内涵 ≝ {Test, Agent, Daemon, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAgentDaemonImportHygiene)}
# 功能 ⊢ {Test_Agent, Agent_Daemon, Daemon_Init}
# =============================================================================



import re
from pathlib import Path

from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_agent_daemon_base_import_smoke() -> None:
    """AgentDaemonBase remains importable via canonical package path."""
    assert AgentDaemonBase.__name__ == "AgentDaemonBase"


def test_agent_daemon_base_source_avoids_synapse_path_hacks() -> None:
    """AgentDaemonBase must use canonical package imports without path mutation."""
    source = (PROJECT_ROOT / "nucleus/Z-Spore/engine/agent_daemon_base.py").read_text(
        encoding="utf-8"
    )

    assert 'sys.path.insert(0, _os.path.join(_os.getcwd(), "nucleus/interfaces"))' not in source
    assert "sys.path.append(os.path.join(_root" not in source
    assert re.search(r"^\s*from synapse import", source, re.MULTILINE) is None
    assert re.search(r"from \.\.interfaces\.synapse import \(", source) is not None
    assert "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (" in source
    assert "from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (" in source
    assert "nucleus.Z_Microkernel.infrastructure.session.workspace_manager" in source
    assert "organs.D_Immunity.organs.syntax_auditor" in source
    assert "from nucleus.Z_Microkernel.organs.capability_registry import (" in source
    assert "from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry" in source
    assert "importlib.util.spec_from_file_location" not in source
