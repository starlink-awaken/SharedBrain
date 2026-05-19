from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for capability match routing tests.
Tags:
  - tests
  - nucleus
  - synapse-router
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Capability Match Import Hygiene ≡ Test
# 内涵 ≝ {Test, Capability, Match, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCapabilityMatchImportHygiene)}
# 功能 ⊢ {Test_Capability, Capability_Match, Match_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_capability_match_uses_canonical_imports() -> None:
    source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_capability_match.py"
    ).read_text(encoding="utf-8")
    impl_source = (PROJECT_ROOT / "organs/D-Execution/organs/capability_matcher.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert re.search(r"^\s*import os$", source, re.MULTILINE) is None
    assert re.search(r"^\s*import sys$", source, re.MULTILINE) is None
    assert "from nucleus.Z_Spore.interfaces import AgentCard, MessageEnvelope" in source
    assert (
        "from nucleus.Z_Microkernel.organs.synapse_router import RoutingStrategy, SynapseRouter"
        in source
    )
    assert re.search(r"^\s*from synapse_registry import", impl_source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.organs.synapse_registry import" in impl_source
    assert "SynapseRegistry" in impl_source
    assert "get_synapse_registry" in impl_source
