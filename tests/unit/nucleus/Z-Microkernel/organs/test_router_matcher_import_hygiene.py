"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for matcher and router tests.
Tags:
  - tests
  - nucleus
  - routing
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_router_and_matcher_tests_use_canonical_imports() -> None:
    matcher_source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_capability_matcher.py"
    ).read_text(encoding="utf-8")
    router_source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_uri_router.py"
    ).read_text(encoding="utf-8")
    matcher_impl_source = (
        PROJECT_ROOT / "organs/D-Execution/organs/role_matcher.py"
    ).read_text(encoding="utf-8")

    for source in (matcher_source, router_source):
        assert "sys.path.insert" not in source

    assert "spec_from_file_location" not in matcher_source
    assert re.search(r"^\s*from intent_particle import", matcher_source, re.MULTILINE) is None
    assert re.search(r"^\s*from role_profile import", matcher_source, re.MULTILINE) is None
    assert "from organs.D_Execution.organs.role_matcher import CapabilityMatcher" in matcher_source
    assert "from organs.D_Execution.organs.intent_particle import IntentParticle" in matcher_source
    assert "from organs.D_Memory.organs.role_profile import " in matcher_source
    assert "from nucleus.Z_Microkernel.organs import BaseMembrane" not in matcher_impl_source
    assert "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane" in matcher_impl_source

    assert re.search(r"^\s*from uri_router import", router_source, re.MULTILINE) is None
    assert "from nucleus.Z_Microkernel.gateways.uri_router import URIRouter" in router_source
