#!/usr/bin/env python3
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
# Test Bos Daemon ≡ Test
# 内涵 ≝ {Test, Bos, Daemon}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosDaemon)}
# 功能 ⊢ {Test_Bos, Bos_Daemon, Daemon_Init}
# =============================================================================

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
    """Verify the canonical bos wrapper exposes the daemon subcommand."""
    bos_script = Path(__file__).parent.parent.parent.parent / "bin" / "bos"
    result = subprocess.run(
        [sys.executable, str(bos_script), "daemon", "--help"],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0
    output = result.stdout.lower()
    assert "usage: bos daemon" in output
    assert "start" in output
    assert "status" in output


def test_bos_daemon_runtime_core_does_not_embed_mcp_bootstrap():
    """Daemon startup should keep MCP as an explicit growth surface, not a bundled core process."""
    daemon_command = Path(__file__).parent.parent.parent.parent / "bin" / "bos_cli" / "daemon_cmd.py"
    content = daemon_command.read_text()
    assert "from organs.D_Gateway.organs.mcp_server import MCPServerManager" not in content
    assert "_build_mcp_runner" not in content
    assert "Optional growth surface: bos mcp start" in content
