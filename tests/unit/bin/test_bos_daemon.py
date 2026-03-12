#!/usr/bin/env python3
"""Tests for bos daemon start command."""
import subprocess
import sys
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
