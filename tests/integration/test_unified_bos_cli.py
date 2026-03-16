import subprocess
import sys
from pathlib import Path

def test_bos_cli_executable():
    """验证 bin/bos 是否可以作为独立的可执行文件运行。"""
    project_root = Path(__file__).parent.parent.parent
    bos_path = project_root / "bin" / "bos"
    
    # 尝试运行 bin/bos --version
    result = subprocess.run(
        [sys.executable, str(bos_path), "--version"],
        capture_output=True,
        text=True
    )
    
    # 目前 bin/bos 是 bash 脚本，用 python 解释器运行必然会报 SyntaxError
    assert result.returncode == 0
    assert "bos-cli" in result.stdout

def test_bos_cli_help():
    """验证 bin/bos --help 是否输出正确。"""
    project_root = Path(__file__).parent.parent.parent
    bos_path = project_root / "bin" / "bos"
    
    result = subprocess.run(
        [str(bos_path), "--help"],
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 0
    assert "SharedBrain B-OS Command Line Interface" in result.stdout
