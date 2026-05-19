from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Domain Import Hygiene ≡ Test
# 内涵 ≝ {Test, Domain, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainImportHygiene)}
# 功能 ⊢ {Test_Domain, Domain_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_domain_integration_tests_avoid_root_path_injection() -> None:
    bos_uri_source = (PROJECT_ROOT / "tests/integration/test_bos_uri_cross_domain.py").read_text(
        encoding="utf-8"
    )
    security_source = (PROJECT_ROOT / "tests/integration/test_security_manager.py").read_text(
        encoding="utf-8"
    )
    vision_source = (PROJECT_ROOT / "tests/integration/test_vision_lifecycle.py").read_text(
        encoding="utf-8"
    )
    growth_source = (PROJECT_ROOT / "tests/integration/test_growth_and_shield.py").read_text(
        encoding="utf-8"
    )
    repro_sync_source = (PROJECT_ROOT / "tests/integration/repro_sync.py").read_text(
        encoding="utf-8"
    )

    for source in (
        bos_uri_source,
        security_source,
        vision_source,
        growth_source,
        repro_sync_source,
    ):
        assert "sys.path.insert" not in source

    assert "from nucleus.Z_Microkernel.organs.uri_router import URIRouter" in (bos_uri_source)
    assert "from organs.D_Immunity.organs.security_manager import SecurityManager" in (
        security_source
    )
    assert "from bootstrap import ensure_project_root_on_sys_path" in vision_source
    assert 'import_module("nucleus.Z_Microkernel.organs.uri_router").Router' in vision_source
    assert "from bootstrap import ensure_project_root_on_sys_path" in growth_source
    assert 'import_module("organs.D_Immunity.organs.intent_auditor").IntentAuditor' in growth_source
    assert 'import_module("organs.D_Logos.organs.tool_factory").ToolFactory' in growth_source
    assert "from tests.integration.bootstrap import ensure_project_root_on_sys_path" in (
        repro_sync_source
    )
    assert "from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery, get_p2p, set_p2p" in (
        repro_sync_source
    )

    assert "from nucleus.Z_Microkernel.organs.uri_router import get_router" in repro_sync_source


def test_integration_conftest_files_use_shared_bootstrap() -> None:
    conftest_source = (PROJECT_ROOT / "tests/integration/conftest.py").read_text(encoding="utf-8")
    wave3_source = (PROJECT_ROOT / "tests/integration/conftest_wave3.py").read_text(
        encoding="utf-8"
    )

    for source in (conftest_source, wave3_source):
        assert "from tests.integration.bootstrap import ensure_project_root_on_sys_path" in source
        assert "sys.path.insert(0" not in source
