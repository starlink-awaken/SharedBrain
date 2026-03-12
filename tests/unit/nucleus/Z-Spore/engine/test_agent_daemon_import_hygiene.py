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

from __future__ import annotations

import re
from pathlib import Path

from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_agent_daemon_base_import_smoke() -> None:
    """AgentDaemonBase remains importable via canonical package path."""
    assert AgentDaemonBase.__name__ == "AgentDaemonBase"


def test_agent_daemon_base_source_avoids_synapse_path_hacks() -> None:
    """AgentDaemonBase must use canonical synapse interface imports."""
    source = (
        PROJECT_ROOT / "nucleus/Z-Spore/engine/agent_daemon_base.py"
    ).read_text(encoding="utf-8")

    assert 'sys.path.insert(0, _os.path.join(_os.getcwd(), "nucleus/interfaces"))' not in source
    assert re.search(r"^\s*from synapse import", source, re.MULTILINE) is None
    assert "from nucleus.interfaces.synapse import (" in source
