from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration
Summary: Import hygiene guardrail for BOS-URI domain integration tests.
Tags:
  - tests
  - integration
  - nucleus
  - uri
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Import Hygiene ≡ Test
# 内涵 ≝ {Test, Uri, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriImportHygiene)}
# 功能 ⊢ {Test_Uri, Uri_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_bos_uri_domain_tests_use_canonical_router_imports() -> None:
    routing_source = (PROJECT_ROOT / "tests/integration/domains/test_bos_uri_routing.py").read_text(
        encoding="utf-8"
    )
    cross_domain_source = (
        PROJECT_ROOT / "tests/integration/domains/test_cross_domain_uri_calls.py"
    ).read_text(encoding="utf-8")

    for source in (routing_source, cross_domain_source):
        assert "sys.path.insert" not in source
        assert "from uri_router import" not in source

    assert "from nucleus.Z_Microkernel.organs.uri_router import URIRouter" in routing_source
    assert "from nucleus.Z_Microkernel.organs.uri_router import Router" in cross_domain_source
