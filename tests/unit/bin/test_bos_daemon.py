#!/usr/bin/env python3
"""Tests for bos daemon start command."""
from pathlib import Path


def test_daemon_start_script_exists():
    """Verify the daemon start script exists."""
    daemon_script = Path(__file__).parent.parent.parent.parent / "bin" / "bos_daemon.py"
    assert daemon_script.exists(), f"Daemon script not found at {daemon_script}"


def test_daemon_script_has_main():
    """Verify the daemon script has a main function."""
    daemon_script = Path(__file__).parent.parent.parent.parent / "bin" / "bos_daemon.py"
    content = daemon_script.read_text()
    assert "def main" in content or "if __name__" in content


def test_bos_cli_has_daemon_command():
    """Verify bos CLI recognizes daemon command."""
    bos_script = Path(__file__).parent.parent.parent.parent / "bin" / "bos"
    content = bos_script.read_text()
    assert "daemon" in content.lower(), "bos CLI should handle 'daemon' command"


def test_bos_daemon_mcp_runner_uses_canonical_imports():
    """MCP runner bootstrap should rely on PYTHONPATH, not inline sys.path hacks."""
    daemon_script = Path(__file__).parent.parent.parent.parent / "bin" / "bos_daemon.py"
    content = daemon_script.read_text()
    assert "from organs.D_Gateway.organs.mcp_server import MCPServerManager" in content
    assert "sys.path.insert(0, {str(bos_root)!r})" not in content
