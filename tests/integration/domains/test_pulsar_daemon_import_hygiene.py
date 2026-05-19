from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/integration/domains
Summary: Import hygiene guardrail for daemon health integration tests.
Tags:
  - tests
  - integration
  - daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Pulsar Daemon Import Hygiene ≡ Test
# 内涵 ≝ {Test, Pulsar, Daemon, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPulsarDaemonImportHygiene)}
# 功能 ⊢ {Test_Pulsar, Pulsar_Daemon, Daemon_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_pulsar_daemon_health_avoids_path_injection_and_file_loader() -> None:
    source = (PROJECT_ROOT / "tests/integration/domains/test_pulsar_daemon_health.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.append" not in source
    assert "spec_from_file_location" not in source
    assert "from nucleus.Z_Microkernel.infrastructure.bos_daemon import api" in source
