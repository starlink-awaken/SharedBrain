"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

import os
import subprocess


class CLITestBase:
    def setup_method(self) -> None:
        self.env = os.environ.copy()
        self.env["BOS_DAEMON_URL"] = "http://127.0.0.1:49999"
        self.env["TERM"] = "dumb"
        self.env["PYTHONPATH"] = os.getcwd()

    def run_cli(self, *args: str, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
        cmd = ["python3", "-m", "bin.bos_cli.main", *args]
        return subprocess.run(
            cmd,
            env=self.env,
            capture_output=True,
            text=True,
            input=input_text,
        )


class TestBosCliProductContracts(CLITestBase):
    def test_status_is_offline_capable(self) -> None:
        result = self.run_cli("status")
        assert result.returncode == 0
        assert "B-OS System Status" in result.stdout

    def test_call_daemon_down_shows_actionable_hint(self) -> None:
        result = self.run_cli("call", "bos://economy/ledger/balance")
        combined = result.stdout + result.stderr

        assert result.returncode == 1
        assert "Could not connect to B-OS Daemon" in combined
        assert "uvicorn bos_daemon.api:app" in combined

    def test_task_status_daemon_down_returns_runtime_error(self) -> None:
        result = self.run_cli("task", "status", "demo-task")
        combined = result.stdout + result.stderr

        assert result.returncode == 1
        assert "Could not connect to B-OS Daemon" in combined
        assert "uvicorn bos_daemon.api:app" in combined

    def test_swarm_radar_daemon_down_returns_runtime_error(self) -> None:
        result = self.run_cli("swarm", "radar")
        combined = result.stdout + result.stderr

        assert result.returncode == 1
        assert "Could not connect to B-OS Daemon" in combined
        assert "uvicorn bos_daemon.api:app" in combined

    def test_memory_query_stays_local_without_daemon(self) -> None:
        result = self.run_cli("memory", "query", "SharedBrain")
        combined = result.stdout + result.stderr

        assert result.returncode == 0
        assert "SharedBrain" in combined

    def test_task_list_stays_local_without_daemon(self) -> None:
        result = self.run_cli("task", "list")
        combined = result.stdout + result.stderr

        assert result.returncode == 0
        assert "Could not connect to B-OS Daemon" not in combined
        assert "No tasks recorded yet." in combined

    def test_status_does_not_claim_passing_tests(self) -> None:
        result = self.run_cli("status")
        combined = result.stdout + result.stderr

        assert result.returncode == 0
        assert "passing" not in combined
        assert "unverified" in combined

    def test_swarm_nodes_gateway_down_shows_actionable_hint(self) -> None:
        result = self.run_cli("swarm", "nodes")
        combined = result.stdout + result.stderr

        assert result.returncode == 1
        assert "Could not connect to B-OS Gateway" in combined
        assert "BOS_GATEWAY_URL" in combined

    def test_task_submit_noninteractive_requires_explicit_yes(self) -> None:
        result = self.run_cli("task", "submit", "--intent", "hello", input_text="")
        combined = result.stdout + result.stderr

        assert result.returncode == 2
        assert "Traceback" not in combined
        assert "--yes" in combined

    def test_task_submit_yes_surfaces_daemon_connection_error(self) -> None:
        result = self.run_cli("task", "submit", "--intent", "hello", "--yes")
        combined = result.stdout + result.stderr

        assert result.returncode == 1
        assert "Could not connect to B-OS Daemon" in combined
        assert "uvicorn bos_daemon.api:app" in combined
