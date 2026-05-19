from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Import hygiene guardrail for the bin bos_daemon swarm standby shim.
Tags:
  - tests
  - unit
  - bin
  - daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Daemon Swarm Standby Import Hygiene ≡ Test
# 内涵 ≝ {Test, Bos, Daemon, Swarm, Standby, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosDaemonSwarmStandbyImportHygiene)}
# 功能 ⊢ {Test_Bos, Bos_Daemon, Daemon_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_bos_daemon_swarm_standby_avoids_import_time_path_hacks() -> None:
    source = (PROJECT_ROOT / "bin/bos_daemon/swarm_standby.py").read_text(encoding="utf-8")

    assert "from nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm import" in source
    assert 'if __name__ == "__main__" and __package__ is None:' in source
    assert "sys.path.insert(0, str(_REPO_ROOT))" not in source
    assert "from bos_daemon.swarm import start_swarm_standby_workers" not in source
