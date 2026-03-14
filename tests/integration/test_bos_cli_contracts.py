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

import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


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

    def run_cli_with_env(
        self,
        env: dict[str, str],
        *args: str,
        cwd: Path,
        input_text: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, "-m", "bin.bos_cli.main", *args]
        return subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            input=input_text,
        )


def _wait_for_health(url: str, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=0.5) as response:
                if response.status == 200:
                    return
        except OSError as exc:
            last_error = exc
            time.sleep(0.2)
    raise AssertionError(f"Daemon did not become healthy at {url}: {last_error}")


def _stop_process(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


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
        assert "run status: passing" not in combined.lower()
        assert "run status: unverified" in combined.lower()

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


class TestBosCliLiveTaskFlow(CLITestBase):
    def test_live_task_flow_persists_across_daemon_restart(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "bos-root"
        bos_root.mkdir()

        api_port = unused_tcp_port_factory()
        daemon_url = f"http://127.0.0.1:{api_port}"
        env = os.environ.copy()
        env.update(
            {
                "BOS_ROOT": str(bos_root),
                "BOS_API_PORT": str(api_port),
                "BOS_DAEMON_URL": daemon_url,
                "TERM": "dumb",
                "PYTHONPATH": str(repo_root),
            }
        )

        init_result = self.run_cli_with_env(env, "init", cwd=repo_root)
        assert init_result.returncode == 0, init_result.stdout + init_result.stderr
        marker = bos_root / "config" / ".bos_initialized"
        assert marker.exists(), "bos init should create config/.bos_initialized under BOS_ROOT"

        daemon_cmd = [
            sys.executable,
            "-m",
            "uvicorn",
            "nucleus.Z_Microkernel.infrastructure.bos_daemon.api:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(api_port),
            "--log-level",
            "warning",
        ]

        daemon = subprocess.Popen(
            daemon_cmd,
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            submit = self.run_cli_with_env(
                env,
                "task",
                "submit",
                "--intent",
                "prove persistent task flow",
                "--yes",
                cwd=repo_root,
            )
            submit_output = submit.stdout + submit.stderr
            assert submit.returncode == 0, submit_output
            task_id_match = re.search(r"Task ID:\s*(VIS-[A-Z0-9]+)", submit_output)
            assert task_id_match, submit_output
            task_id = task_id_match.group(1)

            list_result = self.run_cli_with_env(env, "task", "list", "--json", cwd=repo_root)
            assert list_result.returncode == 0, list_result.stdout + list_result.stderr
            tasks = json.loads(list_result.stdout)
            assert any(
                task.get("task_id") == task_id and task.get("intent") == "prove persistent task flow"
                for task in tasks
            )

            status_result = self.run_cli_with_env(env, "task", "status", task_id, cwd=repo_root)
            status_output = status_result.stdout + status_result.stderr
            assert status_result.returncode == 0, status_output
            assert task_id in status_output
            assert "prove persistent task flow" in status_output
        finally:
            _stop_process(daemon)

        daemon = subprocess.Popen(
            daemon_cmd,
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            db_path = bos_root / "data" / "db" / "organs" / "execution" / "tasks.db"
            assert db_path.exists(), "task DB should persist under BOS_ROOT"

            list_after_restart = self.run_cli_with_env(env, "task", "list", "--json", cwd=repo_root)
            assert list_after_restart.returncode == 0, list_after_restart.stdout + list_after_restart.stderr
            tasks_after_restart = json.loads(list_after_restart.stdout)
            assert any(task.get("task_id") == task_id for task in tasks_after_restart)

            status_after_restart = self.run_cli_with_env(env, "task", "status", task_id, cwd=repo_root)
            restart_output = status_after_restart.stdout + status_after_restart.stderr
            assert status_after_restart.returncode == 0, restart_output
            assert task_id in restart_output
            assert "prove persistent task flow" in restart_output
        finally:
            _stop_process(daemon)
