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
# Test Cli Warnings ≡ Test
# 内涵 ≝ {Test, Cli, Warnings}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCliWarnings)}
# 功能 ⊢ {Test_Cli, Cli_Warnings, Warnings_Init}
# =============================================================================

import subprocess
import sys
from pathlib import Path


def test_cli_bootstrap_no_warnings():
    """验证执行 bos 命令时没有 RuntimeWarning。"""
    project_root = Path(__file__).resolve().parents[2]
    bos_path = project_root / "bin" / "bos"

    # 运行 bos --version
    # 使用 stderr=subprocess.PIPE 来捕获潜在的警告（警告通常输出到 stderr）
    result = subprocess.run(
        [sys.executable, str(bos_path), "--version"], capture_output=True, text=True
    )

    # 检查 stderr 中是否包含 'RuntimeWarning'
    # 目前的版本预期会包含：'<frozen runpy>:128: RuntimeWarning: ...'
    assert "RuntimeWarning" not in result.stderr
    assert result.returncode == 0
