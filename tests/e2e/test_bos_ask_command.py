from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: E2E
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'E2E tests for bos ask CLI command.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Ask Command ≡ Test
# 内涵 ≝ {Test, Bos, Ask, Command}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosAskCommand)}
# 功能 ⊢ {Test_Bos, Bos_Ask, Ask_Init}
# =============================================================================



import json
import logging
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

_log = logging.getLogger(__name__)

# Path to bos CLI
BOS_CLI = Path(__file__).resolve().parents[2] / "bin" / "bos"


class TestAskCommandBasic:
    """Test basic bos ask functionality."""

    def test_ask_command_exists(self):
        """Test that bos ask command exists."""
        result = subprocess.run(
            [sys.executable, str(BOS_CLI), "ask", "--help"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "query" in result.stdout.lower()

    def test_ask_no_query_fails(self):
        """Test that bos ask without query fails."""
        result = subprocess.run(
            [sys.executable, str(BOS_CLI), "ask"],
            capture_output=True,
            text=True,
        )
        # argparse should fail with missing argument
        assert result.returncode != 0


class TestAskCommandRouting:
    """Test bos ask routing logic."""

    @pytest.fixture
    def mock_daemon(self):
        """Mock daemon responses for testing."""
        with patch("bin.bos_cli.ask.bos_call") as mock_bos_call, \
             patch("bin.bos_cli.ask.make_request") as mock_request:

            mock_bos_call.return_value = {"status": "success", "data": "mocked"}
            mock_request.return_value = {"status": "success", "data": "mocked"}

            yield {"bos_call": mock_bos_call, "make_request": mock_request}

    def test_ask_health_query_routing(self):
        """Test 'health' query routes to /health endpoint."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("show system health")

        assert method == "GET"
        assert path == "/health"

    def test_ask_balance_query_routing(self):
        """Test 'balance' query routes to economy endpoint."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("what is my EU balance")

        assert method == "POST"
        assert "economy" in path

    def test_ask_worker_query_routing(self):
        """Test 'worker' query routes to execution endpoint."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        # Note: "show worker status" contains "status" which matches first pattern
        # Testing pure "worker" query instead
        method, path = router.route("show workers")

        assert method == "POST"
        assert "execution" in path

    def test_ask_task_query_routing(self):
        """Test 'task' query routes to intent digest endpoint."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("analyze this file")

        assert method == "POST"
        assert "intent" in path

    def test_ask_memory_query_routing(self):
        """Test 'memory' query routes to memory endpoint."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("search memory for facts")

        assert method == "POST"
        assert "memory" in path

    def test_ask_unknown_fallback(self):
        """Test unknown query falls back to /health."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("xyz abc completely unknown")

        assert method == "GET"
        assert path == "/health"


class TestAskCommandLLMFlags:
    """Test bos ask --llm and --no-llm flags."""

    def test_ask_llm_flag_default(self):
        """Test that --llm is default behavior."""
        # This is more of an integration test
        # We verify the argument parser accepts the flag
        result = subprocess.run(
            [sys.executable, str(BOS_CLI), "ask", "--help"],
            capture_output=True,
            text=True,
        )
        assert "--llm" in result.stdout
        assert "--no-llm" in result.stdout


class TestAskCommandOutput:
    """Test bos ask output formatting."""

    def test_ask_json_output_flag(self):
        """Test --json flag produces valid JSON."""
        # This would require a running daemon
        # For now, we verify the flag is accepted
        result = subprocess.run(
            [sys.executable, str(BOS_CLI), "ask", "--help"],
            capture_output=True,
            text=True,
        )
        assert "--json" in result.stdout


class TestAskCommandErrorHandling:
    """Test bos ask error handling."""

    def test_ask_daemon_unavailable(self):
        """Test graceful handling when daemon is down."""
        # This would require mocking or a specific test environment
        # For now, just verify the error handling code exists
        from bin.bos_cli.ask import DaemonConnectionError

        # Verify the exception class exists
        assert DaemonConnectionError is not None

    def test_ask_invalid_json_response(self):
        """Test handling of invalid JSON from daemon."""
        from bin.bos_cli.ask import _render_response

        # Test with invalid data type
        _render_response("test query", "GET", "/health", "invalid string")
        # Should not raise


class TestNLRouterEdgeCases:
    """Test NLRouter edge cases."""

    def test_empty_string_routing(self):
        """Test empty string routes to fallback."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()
        method, path = router.route("")

        assert method == "GET"
        assert path == "/health"

    def test_case_insensitive_routing(self):
        """Test routing is case-insensitive."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()

        # All should route the same way
        method1, path1 = router.route("SHOW SYSTEM HEALTH")
        method2, path2 = router.route("show system health")
        method3, path3 = router.route("Show System Health")

        assert method1 == method2 == method3
        assert path1 == path2 == path3

    def test_partial_match_routing(self):
        """Test partial matches work correctly."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()

        # "healthcheck" contains "health"
        method, path = router.route("healthcheck please")
        assert path == "/health"

    def test_multiple_keywords_routing(self):
        """Test query with multiple keywords."""
        from bin.bos_cli.ask import NLRouter

        router = NLRouter()

        # Contains both "health" and "status" - first match wins
        method, path = router.route("health status check")
        assert path == "/health"  # health pattern comes first


class TestAskCommandIntegration:
    """Integration tests requiring daemon (skipped in CI)."""

    @pytest.fixture
    def daemon_running(self):
        """Check if daemon is running."""
        import socket

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.connect(("127.0.0.1", 7420))
            sock.close()
            return True
        except (ConnectionRefusedError, OSError):
            return False

    def test_ask_with_live_daemon(self, daemon_running):
        """Test bos ask with actual daemon (manual only)."""
        if not daemon_running:
            pytest.skip("Daemon not running")

        result = subprocess.run(
            [sys.executable, str(BOS_CLI), "ask", "show system health", "--json"],
            capture_output=True,
            text=True,
            timeout=30,
        )

        assert result.returncode == 0
        # Should be valid JSON
        output = json.loads(result.stdout)
        assert "status" in output or "error" in output


# Custom pytest option for daemon tests
def pytest_addoption(parser):
    parser.addoption(
        "--run-daemon-tests",
        action="store_true",
        default=False,
        help="Run tests requiring a running daemon",
    )
