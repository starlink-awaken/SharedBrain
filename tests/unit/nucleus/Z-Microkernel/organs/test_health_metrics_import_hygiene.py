from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for health and metrics integration tests.
Tags:
  - tests
  - nucleus
  - immunity
  - metrics
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Health Metrics Import Hygiene ≡ Test
# 内涵 ≝ {Test, Health, Metrics, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthMetricsImportHygiene)}
# 功能 ⊢ {Test_Health, Health_Metrics, Metrics_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_health_and_metrics_tests_use_canonical_imports() -> None:
    health_source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py"
    ).read_text(encoding="utf-8")
    metrics_source = (
        PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_metrics_integration.py"
    ).read_text(encoding="utf-8")

    for source in (health_source, metrics_source):
        assert "spec_from_file_location" not in source
        assert "sys.path.insert" not in source
        assert "sys.path.append" not in source
        assert "from organs.D_Immunity.organs.health_check import " in source
        assert "from nucleus.Z_Spore.engine.metrics import get_registry" in source
