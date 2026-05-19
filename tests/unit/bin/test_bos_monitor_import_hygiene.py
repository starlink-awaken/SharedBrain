from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Import hygiene guardrail for the bin ops bos_monitor tool.
Tags:
  - tests
  - unit
  - bin
  - ops
  - import-hygiene
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Monitor Import Hygiene ≡ Test
# 内涵 ≝ {Test, Bos, Monitor, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosMonitorImportHygiene)}
# 功能 ⊢ {Test_Bos, Bos_Monitor, Monitor_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = PROJECT_ROOT / "bin" / "ops" / "bos_monitor.py"


def test_bos_monitor_avoids_inline_sys_path_hacks() -> None:
    source = SOURCE_PATH.read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Spore.engine.health_check import (" in source


def test_bos_monitor_module_help_exits_zero() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "bin.ops.bos_monitor", "--help"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "B-OS 监控和诊断工具" in result.stdout
