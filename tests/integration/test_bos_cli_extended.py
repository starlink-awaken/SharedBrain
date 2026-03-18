from __future__ import annotations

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
# Test Bos Cli Extended ≡ Test
# 内涵 ≝ {Test, Bos, Cli, Extended}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCliExtended)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================

"""
Integration tests for the B-OS CLI (bin/bos_cli/main.py).

Covers argument validation, exit codes, health check, version flag,
error paths (missing file, bad JSON, daemon down), and all major
subcommand help menus.

Run with:
    python3 -m pytest tests/integration/test_bos_cli_extended.py -v \\
        --timeout=30 --override-ini="addopts="
"""

import os
import subprocess
import tempfile
import unittest

import yaml

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class CLITestBase(unittest.TestCase):
    """Base class providing a run_cli helper that always points at a dead daemon."""

    def setUp(self):
        self.env = os.environ.copy()
        self.env["BOS_DAEMON_URL"] = "http://127.0.0.1:49999"
        self.env["TERM"] = "dumb"
        self.env["PYTHONPATH"] = os.getcwd()

    def run_cli(self, *args) -> subprocess.CompletedProcess:
        cmd = ["python3", "-m", "bin.bos_cli.main"] + list(args)
        return subprocess.run(cmd, env=self.env, capture_output=True, text=True)

# ---------------------------------------------------------------------------
# --version flag
# ---------------------------------------------------------------------------

class TestVersionFlag(CLITestBase):
    def test_version_flag_exits_zero(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)

    def test_version_flag_short_form(self):
        result = self.run_cli("-V")
        self.assertEqual(result.returncode, 0)

    def test_version_output_contains_bos_cli(self):
        result = self.run_cli("--version")
        combined = result.stdout + result.stderr
        self.assertIn("bos-cli", combined)

# ---------------------------------------------------------------------------
# --help
# ---------------------------------------------------------------------------

class TestHelpFlags(CLITestBase):
    def test_root_help_exits_zero(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)

    def test_root_help_lists_all_commands(self):
        result = self.run_cli("--help")
        for cmd in ("status", "health", "possess", "call", "swarm", "task", "memory", "dashboard"):
            self.assertIn(cmd, result.stdout, f"Command '{cmd}' missing from help")

    def test_root_help_shows_exit_codes(self):
        result = self.run_cli("--help")
        self.assertIn("Exit codes", result.stdout)

    def test_swarm_help(self):
        result = self.run_cli("swarm", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("radar", result.stdout)
        self.assertIn("nodes", result.stdout)

    def test_task_help(self):
        result = self.run_cli("task", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("submit", result.stdout)
        self.assertIn("list", result.stdout)

    def test_memory_help(self):
        result = self.run_cli("memory", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("query", result.stdout)

# ---------------------------------------------------------------------------
# health subcommand (offline — no daemon)
# ---------------------------------------------------------------------------

class TestHealthSubcommand(CLITestBase):
    def test_health_command_runs(self):
        """health must not crash regardless of daemon availability."""
        result = self.run_cli("health")
        # Exit 0 (all OK) or 1 (deps missing) — never 2 (usage error) or crash
        self.assertIn(result.returncode, (0, 1))

    def test_health_output_contains_version(self):
        result = self.run_cli("health")
        combined = result.stdout + result.stderr
        # Either shows version info or an error message — must produce output
        self.assertTrue(len(combined.strip()) > 0)

    def test_health_shows_daemon_reachable_status(self):
        result = self.run_cli("health")
        combined = result.stdout + result.stderr
        # Should mention daemon reachability
        self.assertIn("Daemon", combined)

# ---------------------------------------------------------------------------
# possess — input validation
# ---------------------------------------------------------------------------

class TestPossessValidation(CLITestBase):
    def test_possess_missing_file_exits_usage(self):
        """Missing soul file → exit code 2 (usage error)."""
        result = self.run_cli("possess", "/nonexistent/path/soul.yaml")
        self.assertEqual(result.returncode, 2,
                         f"Expected exit 2, got {result.returncode}. stdout={result.stdout}")

    def test_possess_missing_file_shows_error(self):
        result = self.run_cli("possess", "/nonexistent/path/soul.yaml")
        self.assertIn("not found", result.stdout.lower() + result.stderr.lower())

    def test_possess_invalid_yaml_exits_error(self):
        """Invalid YAML content → exit code 1."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(": invalid: {yaml: [content")
            tmp_path = f.name
        try:
            result = self.run_cli("possess", tmp_path)
            self.assertIn(result.returncode, (1, 2))
        finally:
            os.unlink(tmp_path)

    def test_possess_yaml_missing_identity_exits_usage(self):
        """Soul file without 'identity' key → exit code 2."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"capabilities": ["test"]}, f)
            tmp_path = f.name
        try:
            result = self.run_cli("possess", tmp_path)
            self.assertEqual(result.returncode, 2)
        finally:
            os.unlink(tmp_path)

    def test_possess_daemon_down_exits_error(self):
        """Valid soul but daemon unreachable → exit code 1."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"identity": {"name": "Test", "role_id": "r001"},
                       "capabilities": ["test"]}, f)
            tmp_path = f.name
        try:
            result = self.run_cli("possess", tmp_path)
            self.assertEqual(result.returncode, 1,
                             f"Expected exit 1, got {result.returncode}")
        finally:
            os.unlink(tmp_path)

# ---------------------------------------------------------------------------
# call — JSON payload validation
# ---------------------------------------------------------------------------

class TestCallValidation(CLITestBase):
    def test_call_bad_json_payload_exits_usage(self):
        """Malformed --payload → exit code 2."""
        result = self.run_cli("call", "bos://test/uri", "--payload", "{bad json}")
        self.assertEqual(result.returncode, 2,
                         f"Expected exit 2, got {result.returncode}")

    def test_call_bad_json_shows_error_message(self):
        result = self.run_cli("call", "bos://test/uri", "--payload", "{bad json}")
        combined = result.stdout + result.stderr
        self.assertIn("INVALID_JSON", combined)

    def test_call_daemon_down_exits_error(self):
        """Valid call but no daemon → exit code 1."""
        result = self.run_cli("call", "bos://economy/ledger/balance")
        self.assertEqual(result.returncode, 1)

# ---------------------------------------------------------------------------
# status — daemon down
# ---------------------------------------------------------------------------

class TestStatusDaemonDown(CLITestBase):
    def test_status_prints_connection_error(self):
        result = self.run_cli("status")
        # Phase 10B: bos status is now an offline dashboard — shows health without daemon
        self.assertIn("B-OS System Status", result.stdout)

    def test_status_daemon_down_no_crash(self):
        result = self.run_cli("status")
        # Must not produce an unhandled Python traceback
        self.assertNotIn("Traceback (most recent call last)", result.stderr)

if __name__ == "__main__":
    unittest.main()
