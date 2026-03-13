"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for domain-level integration tests.
Tags:
  - tests
  - integration
  - domains
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_domain_integration_tests_avoid_root_path_injection() -> None:
    bos_uri_source = (
        PROJECT_ROOT / "tests/integration/test_bos_uri_cross_domain.py"
    ).read_text(encoding="utf-8")
    security_source = (
        PROJECT_ROOT / "tests/integration/test_security_manager.py"
    ).read_text(encoding="utf-8")

    for source in (bos_uri_source, security_source):
        assert "sys.path.insert" not in source

    assert "from nucleus.Z_Microkernel.organs.uri_router import URIRouter" in (
        bos_uri_source
    )
    assert "from organs.D_Immunity.organs.security_manager import SecurityManager" in (
        security_source
    )
