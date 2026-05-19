from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for the Z-Spore UniversalWorker engine.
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
# Test Universal Worker Import Hygiene ≡ Test
# 内涵 ≝ {Test, Universal, Worker, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUniversalWorkerImportHygiene)}
# 功能 ⊢ {Test_Universal, Universal_Worker, Worker_Init}
# =============================================================================



from pathlib import Path

from nucleus.Z_Spore.engine.universal_worker import UniversalWorker

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_universal_worker_import_smoke() -> None:
    assert UniversalWorker.__name__ == "UniversalWorker"


def test_universal_worker_source_uses_package_imports() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Spore/engine/universal_worker.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.insert" not in source
    assert "from agent_daemon_base import AgentDaemonBase" not in source
    assert "from worker_profile import WORKER_REGISTRY, get_worker_profile" not in source
    assert "from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase" in source
    assert (
        "from nucleus.Z_Spore.engine.worker_profile import WORKER_REGISTRY, get_worker_profile"
        in source
    )
