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
import sqlite3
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
        self.env["BOS_NON_INTERACTIVE"] = "1"

    def run_cli(
        self, *args: str, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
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
        # Ensure non-interactive mode for all integration tests
        env = env.copy()
        env.setdefault("BOS_NON_INTERACTIVE", "1")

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


def _wait_for_unavailable(url: str, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=0.5):
                time.sleep(0.2)
        except OSError:
            return
    raise AssertionError(f"Daemon still reachable at {url}")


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
        assert "DAEMON_UNREACHABLE" in combined
        assert "bos daemon start" in combined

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
        assert "DAEMON_UNREACHABLE" not in combined
        assert "No tasks recorded yet" in combined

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
        assert "DAEMON_UNREACHABLE" in combined
        assert "bos daemon start" in combined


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
                task.get("task_id") == task_id
                and task.get("intent") == "prove persistent task flow"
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
            assert list_after_restart.returncode == 0, (
                list_after_restart.stdout + list_after_restart.stderr
            )
            tasks_after_restart = json.loads(list_after_restart.stdout)
            assert any(task.get("task_id") == task_id for task in tasks_after_restart)

            status_after_restart = self.run_cli_with_env(
                env, "task", "status", task_id, cwd=repo_root
            )
            restart_output = status_after_restart.stdout + status_after_restart.stderr
            assert status_after_restart.returncode == 0, restart_output
            assert task_id in restart_output
            assert "prove persistent task flow" in restart_output
        finally:
            _stop_process(daemon)


class TestBosCliLiveDaemonLifecycle(CLITestBase):
    def test_daemon_start_and_stop_manage_live_processes(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "daemon-root"
        bos_root.mkdir()

        api_port = unused_tcp_port_factory()
        health_port = unused_tcp_port_factory()
        mcp_port = unused_tcp_port_factory()
        env = os.environ.copy()
        env.update(
            {
                "BOS_ROOT": str(bos_root),
                "BOS_API_PORT": str(api_port),
                "BOS_HEALTH_PORT": str(health_port),
                "BOS_MCP_PORT": str(mcp_port),
                "BOS_DAEMON_URL": f"http://127.0.0.1:{api_port}",
                "TERM": "dumb",
                "PYTHONPATH": str(repo_root),
            }
        )

        pid_file = bos_root / ".bos_daemon.pid"
        log_file = bos_root / "logs" / "bos_daemon.log"
        api_url = f"http://127.0.0.1:{api_port}"
        health_url = f"http://127.0.0.1:{health_port}"
        mcp_url = f"http://127.0.0.1:{mcp_port}"

        try:
            start_result = self.run_cli_with_env(env, "daemon", "start", cwd=repo_root)
            start_output = start_result.stdout + start_result.stderr
            assert start_result.returncode == 0, start_output
            assert pid_file.exists(), "bos daemon start should create a PID bundle"
            assert log_file.exists(), "bos daemon start should create a daemon log"

            _wait_for_health(api_url)
            _wait_for_health(health_url)
            _wait_for_health(mcp_url)

            status_result = self.run_cli_with_env(env, "daemon", "status", cwd=repo_root)
            status_output = status_result.stdout + status_result.stderr
            assert status_result.returncode == 0, status_output
            assert "ONLINE" in status_output

            stop_result = self.run_cli_with_env(env, "daemon", "stop", cwd=repo_root)
            stop_output = stop_result.stdout + stop_result.stderr
            assert stop_result.returncode == 0, stop_output
            assert not pid_file.exists(), "bos daemon stop should remove the PID bundle"

            _wait_for_unavailable(api_url)
            _wait_for_unavailable(health_url)
            _wait_for_unavailable(mcp_url)

            status_after_stop = self.run_cli_with_env(env, "daemon", "status", cwd=repo_root)
            combined = status_after_stop.stdout + status_after_stop.stderr
            assert status_after_stop.returncode == 0, combined
            assert "OFFLINE" in combined
        finally:
            self.run_cli_with_env(env, "daemon", "stop", cwd=repo_root)


class TestBosCliLiveResultsFlow(CLITestBase):
    def test_live_results_commands_show_persisted_execution_results(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "results-root"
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

            db_path = bos_root / "data" / "db" / "organs" / "execution" / "tasks.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(db_path) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS task_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        task_id TEXT NOT NULL,
                        worker_id TEXT NOT NULL,
                        success INTEGER NOT NULL,
                        output TEXT NOT NULL,
                        eu_consumed REAL NOT NULL,
                        duration_s REAL NOT NULL,
                        quality_score REAL NOT NULL,
                        error TEXT NOT NULL,
                        created_at REAL NOT NULL
                    )
                    """
                )
                conn.execute("DELETE FROM task_results")
                conn.execute(
                    """
                    INSERT INTO task_results (
                        task_id, worker_id, success, output, eu_consumed,
                        duration_s, quality_score, error, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "task-result-001",
                        "worker-result-A",
                        1,
                        "hello from persisted result",
                        2.5,
                        0.75,
                        0.95,
                        "",
                        time.time(),
                    ),
                )
                conn.commit()

            list_result = self.run_cli_with_env(env, "results", "list", cwd=repo_root)
            list_output = list_result.stdout + list_result.stderr
            assert list_result.returncode == 0, list_output
            assert "task-result-001" in list_output
            assert "worker-result-A" in list_output

            show_result = self.run_cli_with_env(
                env, "results", "show", "task-result-001", cwd=repo_root
            )
            show_output = show_result.stdout + show_result.stderr
            assert show_result.returncode == 0, show_output
            assert "task-result-001" in show_output
            assert "hello from persisted result" in show_output
        finally:
            _stop_process(daemon)


class TestBosCliMockHelloWorldDemo(CLITestBase):
    def test_mock_hello_world_demo_runs_end_to_end(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        result = subprocess.run(
            [sys.executable, "demos/examples/cli_mock_hello_world.py"],
            cwd=str(repo_root),
            env={**os.environ, "PYTHONPATH": str(repo_root), "TERM": "dumb"},
            capture_output=True,
            text=True,
        )
        output = result.stdout + result.stderr

        assert result.returncode == 0, output
        assert "CLI mock hello-world completed" in output
        assert "Task ID:" in output
        assert "hello from mock worker" in output
