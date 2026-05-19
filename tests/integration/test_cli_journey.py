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
# Test Cli Journey ≡ Test
# 内涵 ≝ {Test, Cli, Journey}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCliJourney)}
# 功能 ⊢ {Test_Cli, Cli_Journey, Journey_Init}
# =============================================================================

# ---
# domain: D-Gateway
# layer: integration-test
# status: active
# ---
"""
CLI user-journey integration tests.

Validates the complete ``bos`` CLI journey: argument parsing,
handler invocation, state management, and error handling.

Each test invokes the CLI as a subprocess (``python3 -m bin.bos_cli.main``)
with ``BOS_NON_INTERACTIVE=1`` and a dead-daemon URL so no live daemon is
required.  File-system state is isolated via ``tmp_path`` + ``BOS_ROOT``.
"""


import json
import os
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _base_env() -> dict[str, str]:
    """Return a sanitised env dict suitable for CLI subprocess calls."""
    env = os.environ.copy()
    env["BOS_DAEMON_URL"] = "http://127.0.0.1:49999"  # unreachable
    env["BOS_ENV"] = "test"
    env["TERM"] = "dumb"
    env["PYTHONPATH"] = str(PROJECT_ROOT)
    env["BOS_NON_INTERACTIVE"] = "1"
    env["NO_COLOR"] = "1"
    return env


def run_cli(
    *args: str,
    env_override: dict[str, str] | None = None,
    cwd: Path | str | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run the bos CLI in a subprocess and return the result."""
    env = _base_env()
    if env_override:
        env.update(env_override)
    cmd = [sys.executable, "-m", "bin.bos_cli.main", *args]
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )


# ═══════════════════════════════════════════════════════════════════════════
# CLI Smoke Tests — command parsing and handler invocation
# ═══════════════════════════════════════════════════════════════════════════


class TestCLISmokeTests:
    """Basic smoke tests proving commands parse and produce output."""

    def test_cli_help_output(self) -> None:
        """``bos --help`` produces valid help text with known subcommands."""
        result = run_cli("--help")
        assert result.returncode == 0
        combined = result.stdout + result.stderr
        assert "SharedBrain" in combined or "B-OS" in combined
        for cmd in ("status", "health", "call", "init", "doctor", "version"):
            assert cmd in combined, f"Expected subcommand '{cmd}' in help output"

    def test_cli_help_quick_start_includes_task_journey(self) -> None:
        result = run_cli("help")
        assert result.returncode == 0
        combined = result.stdout + result.stderr
        assert 'bos task submit --intent "Summarise the current repository status" --yes' in combined
        assert "bos task status <task_id>" in combined
        assert "bos results show <task_id>" in combined

    def test_cli_init_creates_identity(self, tmp_path: Path) -> None:
        """``bos init`` creates node_identity.json under the workspace."""
        config_dir = tmp_path / "config"
        config_dir.mkdir()

        result = run_cli(
            "init",
            "--json",
            env_override={"BOS_ROOT": str(tmp_path)},
            cwd=tmp_path,
        )

        combined = result.stdout + result.stderr
        assert result.returncode == 0, f"init failed: {combined}"
        identity_file = config_dir / "node_identity.json"
        assert identity_file.exists(), "node_identity.json not created"
        data = json.loads(identity_file.read_text())
        assert "node_id" in data
        assert "ollama_url" in data

    def test_cli_doctor_runs_checks(self) -> None:
        """``bos doctor --json`` runs health checks and returns structured output."""
        result = run_cli("doctor", "--json")
        combined = result.stdout + result.stderr
        # Doctor should never crash — it either succeeds or exits 1 with --fail-fast
        assert result.returncode in (0, 1), f"doctor crashed: {combined}"
        # JSON output should be parseable
        try:
            data = json.loads(result.stdout)
            assert "overall" in data
            assert "checks" in data
        except json.JSONDecodeError:
            # Non-JSON output is also acceptable (e.g. rich table)
            assert len(combined) > 0, "doctor produced no output"

    def test_cli_pulse_parses_args(self) -> None:
        """``bos pulse --limit 5`` accepts --limit flag without crashing."""
        # Pulse will try to contact the daemon and fail, but should not crash
        result = run_cli("pulse", "--limit", "5")
        # Exit 0 (printed panel with error) or 1 (daemon error) are both valid
        assert result.returncode in (0, 1), f"pulse crashed: rc={result.returncode}"
        combined = result.stdout + result.stderr
        assert len(combined) > 0, "pulse produced no output"

    def test_cli_call_parses_uri(self) -> None:
        """``bos call bos://execution/status`` parses the URI and attempts the call."""
        result = run_cli("call", "bos://execution/status")
        # Will fail because daemon is unreachable, but should parse the URI
        assert result.returncode in (0, 1), f"call crashed: rc={result.returncode}"
        combined = result.stdout + result.stderr
        # Should mention daemon/connection issue, not a parse error
        assert "usage" not in combined.lower() or "uri" not in combined.lower()

    def test_cli_version_output(self) -> None:
        """``bos version`` prints version information."""
        result = run_cli("version")
        assert result.returncode == 0
        combined = result.stdout + result.stderr
        assert "B-OS" in combined or "bos-cli" in combined


# ═══════════════════════════════════════════════════════════════════════════
# CLI → Handler Integration
# ═══════════════════════════════════════════════════════════════════════════


class TestCLIHandlerIntegration:
    """Tests verifying that CLI commands drive real handler logic."""

    def test_init_then_doctor_flow(self, tmp_path: Path) -> None:
        """After ``bos init``, ``bos doctor`` sees a healthy-ish state."""
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_extra = {"BOS_ROOT": str(tmp_path)}

        # Step 1 — init
        init_result = run_cli("init", "--json", env_override=env_extra, cwd=tmp_path)
        assert init_result.returncode == 0, f"init failed: {init_result.stdout}"

        # Step 2 — doctor (should not crash; may warn about missing components)
        doc_result = run_cli("doctor", "--json", env_override=env_extra, cwd=tmp_path)
        assert doc_result.returncode in (0, 1), f"doctor crashed: {doc_result.stderr}"
        combined = doc_result.stdout + doc_result.stderr
        assert len(combined) > 0

    def test_init_creates_version_json(self) -> None:
        """version.json is readable after a fresh clone (pre-existing in repo)."""
        vf = PROJECT_ROOT / "version.json"
        assert vf.exists(), "version.json must exist in repo root"
        data = json.loads(vf.read_text())
        assert "version" in data
        result = run_cli("version")
        assert result.returncode == 0
        assert data["version"] in result.stdout

    def test_cli_call_execution_uri(self) -> None:
        """``bos call bos://execution/status`` reaches the router (daemon-gated)."""
        result = run_cli("call", "bos://execution/status")
        combined = result.stdout + result.stderr
        # Because daemon is down, we expect rc=1 with connection error
        assert result.returncode == 1, (
            f"Expected exit 1 (daemon unreachable) but got {result.returncode}"
        )
        lower = combined.lower()
        assert (
            "daemon" in lower or "unreachable" in lower or "connection" in lower or "error" in lower
        ), f"Expected daemon-related error, got: {combined}"

    def test_init_json_output_structure(self, tmp_path: Path) -> None:
        """``bos init --json`` returns well-structured JSON with context."""
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_extra = {"BOS_ROOT": str(tmp_path)}

        result = run_cli("init", "--json", env_override=env_extra, cwd=tmp_path)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["status"] == "success"
        assert "config" in data
        assert "context" in data
        assert "elapsed_s" in data

    def test_health_offline_succeeds(self) -> None:
        """``bos health`` works fully offline without daemon."""
        result = run_cli("health")
        # health is offline — should never crash
        assert result.returncode in (0, 1)
        combined = result.stdout + result.stderr
        assert len(combined) > 0


# ═══════════════════════════════════════════════════════════════════════════
# Error Handling
# ═══════════════════════════════════════════════════════════════════════════


class TestCLIErrorHandling:
    """Tests for graceful error handling and clear user-facing messages."""

    def test_cli_unknown_command_shows_help(self) -> None:
        """Unknown subcommand exits with code 2 and helpful message."""
        result = run_cli("notarealcommand")
        assert result.returncode == 2
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "unknown command" in lower or "invalid choice" in lower or "error" in lower, (
            f"Expected error message for unknown command, got: {combined}"
        )

    def test_cli_call_invalid_uri_error(self) -> None:
        """``bos call`` with invalid URI produces a clear error."""
        # Call with something that is not a valid bos:// URI
        result = run_cli("call", "not-a-valid-uri")
        # Should still attempt the call (parser accepts any string for uri),
        # and fail at daemon level
        assert result.returncode in (1, 2), f"Expected error exit, got rc={result.returncode}"

    def test_cli_call_bad_json_payload(self) -> None:
        """``bos call`` with malformed --payload JSON exits with code 2."""
        result = run_cli("call", "bos://execution/status", "--payload", "{bad json!!}")
        assert result.returncode == 2, (
            f"Expected EXIT_USAGE (2) for bad JSON, got {result.returncode}"
        )
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "json" in lower or "invalid" in lower or "error" in lower

    def test_cli_init_idempotent(self, tmp_path: Path) -> None:
        """Running ``bos init`` twice doesn't corrupt state."""
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_extra = {"BOS_ROOT": str(tmp_path)}

        # First init
        r1 = run_cli("init", "--json", env_override=env_extra, cwd=tmp_path)
        assert r1.returncode == 0
        first_data = json.loads(r1.stdout)
        assert first_data["status"] == "success"

        # Read marker
        marker = config_dir / ".bos_initialized"
        assert marker.exists()
        marker_content_before = marker.read_text()

        # Read identity
        identity = config_dir / "node_identity.json"
        assert identity.exists()
        identity_before = identity.read_text()

        # Second init — should be idempotent
        r2 = run_cli("init", "--json", env_override=env_extra, cwd=tmp_path)
        assert r2.returncode == 0
        second_data = json.loads(r2.stdout)
        assert second_data["status"] == "success"

        # Marker context: role/plugin counts should be stable; domain_count may
        # grow between runs because the first init can create state that the
        # second run discovers (e.g. doctor imports materialise directories).
        marker_data_before = json.loads(marker_content_before)
        marker_data_after = json.loads(marker.read_text())
        ctx_before = marker_data_before.get("context", {})
        ctx_after = marker_data_after.get("context", {})
        assert ctx_before.get("role_count") == ctx_after.get("role_count"), (
            "init marker role_count should be stable across re-runs"
        )
        assert ctx_before.get("plugin_count") == ctx_after.get("plugin_count"), (
            "init marker plugin_count should be stable across re-runs"
        )
        assert ctx_after.get("domain_count", 0) >= ctx_before.get("domain_count", 0), (
            "domain_count should not decrease across re-runs"
        )
        # Identity ollama_url should be preserved across re-runs
        identity_data_before = json.loads(identity_before)
        identity_data_after = json.loads(identity.read_text())
        assert identity_data_before.get("ollama_url") == identity_data_after.get("ollama_url"), (
            "init should preserve identity config across re-runs"
        )

    def test_cli_missing_required_subcommand(self) -> None:
        """Invoking ``bos`` with no subcommand shows quick-start help."""
        result = run_cli()
        assert result.returncode in (0, 2)
        combined = result.stdout + result.stderr
        assert len(combined) > 0, "expected help or quick-start output"

    def test_cli_call_missing_uri(self) -> None:
        """``bos call`` without a URI argument exits with code 2."""
        result = run_cli("call")
        assert result.returncode == 2
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "uri" in lower or "required" in lower or "error" in lower

    def test_cli_did_you_mean_suggestion(self) -> None:
        """Typo near a known command triggers did-you-mean suggestion."""
        result = run_cli("statu")  # close to "status"
        assert result.returncode == 2
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "did you mean" in lower or "status" in lower or "unknown command" in lower


# ═══════════════════════════════════════════════════════════════════════════
# CLI User Journey — end-to-end subcommand validation
# ═══════════════════════════════════════════════════════════════════════════


class TestCLIUserJourney:
    """Validate the full CLI user journey across key subcommands.

    Each test runs the actual CLI via subprocess and checks:
      • exit code is 0 (or expected non-zero)
      • output contains expected keywords
      • no Python tracebacks in stderr
    """

    @staticmethod
    def _assert_no_traceback(result: subprocess.CompletedProcess[str]) -> None:
        """Assert stderr contains no Python traceback."""
        assert "Traceback (most recent call last)" not in result.stderr, (
            f"Unexpected traceback in stderr:\n{result.stderr}"
        )

    def test_cli_help(self) -> None:
        """``bos --help`` outputs help text listing known subcommands."""
        result = run_cli("--help")
        self._assert_no_traceback(result)
        assert result.returncode == 0
        combined = result.stdout + result.stderr
        for keyword in ("doctor", "pulse", "economy", "memory", "roles"):
            assert keyword in combined, f"Expected '{keyword}' in help output"

    def test_cli_pulse(self) -> None:
        """``bos pulse --limit 5`` runs the pulse monitor without crashing."""
        result = run_cli("pulse", "--limit", "5")
        self._assert_no_traceback(result)
        assert result.returncode in (0, 1), f"pulse exited with unexpected code {result.returncode}"
        combined = result.stdout + result.stderr
        assert len(combined) > 0, "pulse produced no output"

    def test_cli_doctor(self) -> None:
        """``bos doctor --json`` runs diagnostics and returns structured data."""
        result = run_cli("doctor", "--json")
        self._assert_no_traceback(result)
        assert result.returncode in (0, 1), (
            f"doctor exited with unexpected code {result.returncode}"
        )
        try:
            data = json.loads(result.stdout)
            assert "checks" in data, "doctor JSON missing 'checks' key"
        except json.JSONDecodeError:
            combined = result.stdout + result.stderr
            assert len(combined) > 0, "doctor produced no output"

    def test_cli_economy_balance(self) -> None:
        """``bos economy balance`` prints EU balance information."""
        result = run_cli("economy", "balance")
        self._assert_no_traceback(result)
        assert result.returncode == 0, (
            f"economy balance failed (rc={result.returncode}): {result.stderr}"
        )
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "balance" in lower or "eu" in lower, (
            f"Expected balance/EU keywords in output, got: {combined}"
        )

    def test_cli_memory_stats(self) -> None:
        """``bos memory stats`` reports memory tier statistics."""
        result = run_cli("memory", "stats")
        self._assert_no_traceback(result)
        assert result.returncode == 0, (
            f"memory stats failed (rc={result.returncode}): {result.stderr}"
        )
        combined = result.stdout + result.stderr
        lower = combined.lower()
        assert "memory" in lower or "hot" in lower or "entries" in lower, (
            f"Expected memory-related keywords in output, got: {combined}"
        )

    def test_cli_roles_list(self) -> None:
        """``bos roles list`` enumerates available agent roles."""
        result = run_cli("roles", "list")
        self._assert_no_traceback(result)
        assert result.returncode == 0, (
            f"roles list failed (rc={result.returncode}): {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "role" in combined.lower() or len(combined) > 10, (
            f"Expected role listing output, got: {combined}"
        )
