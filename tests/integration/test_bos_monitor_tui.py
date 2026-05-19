"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Monitor Tui ≡ Test
# 内涵 ≝ {Test, Bos, Monitor, Tui}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosMonitorTui)}
# 功能 ⊢ {Test_Bos, Bos_Monitor, Monitor_Init}
# =============================================================================

import subprocess
import sys
from pathlib import Path


def test_bos_monitor_command():
    """验证 bos monitor 命令是否注册且能正常响应。"""
    project_root = Path(__file__).parent.parent.parent
    bos_path = project_root / "bin" / "bos"

    result = subprocess.run(
        [sys.executable, str(bos_path), "monitor", "--help"], capture_output=True, text=True
    )

    # 只要能解析 --help 且退出码为 0，说明注册成功
    assert result.returncode == 0
    assert "Compatibility alias" in result.stdout or "bos pulse" in result.stdout


def test_bos_pulse_command():
    """验证 bos pulse 命令是否正常响应。"""
    project_root = Path(__file__).parent.parent.parent
    bos_path = project_root / "bin" / "bos"

    result = subprocess.run(
        [sys.executable, str(bos_path), "pulse", "--help"], capture_output=True, text=True
    )

    assert result.returncode == 0
    assert "BOS-URI" in result.stdout
