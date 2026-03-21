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
        [sys.executable, str(bos_path), "--version"],
        capture_output=True,
        text=True
    )
    
    # 检查 stderr 中是否包含 'RuntimeWarning'
    # 目前的版本预期会包含：'<frozen runpy>:128: RuntimeWarning: ...'
    assert "RuntimeWarning" not in result.stderr
    assert result.returncode == 0
