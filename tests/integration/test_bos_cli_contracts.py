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
# Test Bos Cli Contracts ≡ Test
# 内涵 ≝ {Test, Bos, Cli, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCliContracts)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================



import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest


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

    def test_memory_query_reports_local_snapshot_source(self, tmp_path: Path) -> None:
        result = self.run_cli_with_env(
            {
                "BOS_ROOT": str(tmp_path),
                "BOS_DAEMON_URL": "http://127.0.0.1:49999",
                "TERM": "dumb",
                "PYTHONPATH": str(Path(__file__).resolve().parents[2]),
            },
            "memory",
            "query",
            "SharedBrain",
            cwd=Path(__file__).resolve().parents[2],
        )
        combined = result.stdout + result.stderr

        assert result.returncode == 0
        assert "local offline snapshot" in combined.lower()
        assert "daemon not consulted" in combined.lower()
        assert str(tmp_path) in combined

    def test_task_list_stays_local_without_daemon(self) -> None:
        result = self.run_cli("task", "list")
        combined = result.stdout + result.stderr

        assert result.returncode == 0
        assert "DAEMON_UNREACHABLE" not in combined
        assert "remote task history is unavailable" in combined
        assert "bos daemon start" in combined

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
        assert "bos doctor" in combined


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
            assert f"bos task status {task_id}" in submit_output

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
            assert "bos task submit --intent" in start_output
            assert "bos mcp start" in start_output

            pid_bundle = json.loads(pid_file.read_text(encoding="utf-8"))
            assert set(pid_bundle) == {"api_pid", "health_pid"}
            _wait_for_health(api_url)
            _wait_for_health(health_url)
            _wait_for_unavailable(mcp_url)

            status_result = self.run_cli_with_env(env, "daemon", "status", cwd=repo_root)
            status_output = status_result.stdout + status_result.stderr
            assert status_result.returncode == 0, status_output
            assert "ONLINE" in status_output

            stop_result = self.run_cli_with_env(env, "daemon", "stop", cwd=repo_root)
            stop_output = stop_result.stdout + stop_result.stderr
            assert stop_result.returncode == 0, stop_output
            assert "sending SIGKILL" not in stop_output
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

    def test_daemon_start_ignores_busy_mcp_port(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "daemon-root-mcp-busy"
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

        blocker = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(mcp_port), "--bind", "127.0.0.1"],
            cwd=str(bos_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

        api_url = f"http://127.0.0.1:{api_port}"
        health_url = f"http://127.0.0.1:{health_port}"

        try:
            time.sleep(0.5)
            start_result = self.run_cli_with_env(env, "daemon", "start", cwd=repo_root)
            start_output = start_result.stdout + start_result.stderr
            assert start_result.returncode == 0, start_output
            _wait_for_health(api_url)
            _wait_for_health(health_url)
        finally:
            self.run_cli_with_env(env, "daemon", "stop", cwd=repo_root)
            _stop_process(blocker)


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

    def test_governance_apply_action_round_trips_through_persisted_results(
        self,
        tmp_path: Path,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "governance-results-root"
        bos_root.mkdir()

        env = os.environ.copy()
        env.update(
            {
                "BOS_ROOT": str(bos_root),
                "BOS_DAEMON_URL": "http://127.0.0.1:49999",
                "TERM": "dumb",
                "PYTHONPATH": str(repo_root),
            }
        )

        init_result = self.run_cli_with_env(env, "init", cwd=repo_root)
        assert init_result.returncode == 0, init_result.stdout + init_result.stderr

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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute("DELETE FROM task_results")
            conn.execute(
                """
                INSERT INTO task_results (
                    task_id, worker_id, success, output, eu_consumed,
                    duration_s, quality_score, error, orchestration_id,
                    orchestration_target, orchestration_goal, control_plane,
                    controller_session_id, controller_node_id, governance_status,
                    governance_history, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                    "orch-001",
                    "analysis-worker",
                    "perform governance-sensitive task",
                    "cockpit",
                    "cockpit-session-1",
                    "cockpit-root",
                    "ACTIVE",
                    "[]",
                    time.time(),
                ),
            )
            conn.commit()

        audit_before = self.run_cli_with_env(
            env,
            "governance",
            "audit-results",
            "--task-id",
            "task-result-001",
            "--json",
            cwd=repo_root,
        )
        audit_before_output = audit_before.stdout + audit_before.stderr
        assert audit_before.returncode == 0, audit_before_output
        before_records = json.loads(audit_before.stdout)
        assert len(before_records) == 1
        assert before_records[0]["task_id"] == "task-result-001"
        assert before_records[0]["worker_id"] == "worker-result-A"
        assert before_records[0]["governance_status"] == "ACTIVE"
        assert before_records[0]["controller_node_id"] == "cockpit-root"

        apply_action = self.run_cli_with_env(
            env,
            "governance",
            "apply-action",
            "--task-id",
            "task-result-001",
            "--worker-id",
            "worker-result-A",
            "--action",
            "freeze",
            "--actor-id",
            "governance-core",
            "--reason",
            "manual freeze",
            cwd=repo_root,
        )
        apply_output = apply_action.stdout + apply_action.stderr
        assert apply_action.returncode == 0, apply_output
        assert "FROZEN" in apply_output
        assert "manual freeze" in apply_output

        audit_after = self.run_cli_with_env(
            env,
            "governance",
            "audit-results",
            "--task-id",
            "task-result-001",
            "--json",
            cwd=repo_root,
        )
        audit_after_output = audit_after.stdout + audit_after.stderr
        assert audit_after.returncode == 0, audit_after_output
        records = json.loads(audit_after.stdout)
        assert len(records) == 1
        assert records[0]["task_id"] == "task-result-001"
        assert records[0]["worker_id"] == "worker-result-A"
        assert records[0]["governance_status"] == "FROZEN"
        assert records[0]["last_action"] == "FREEZE"
        assert records[0]["last_reason"] == "manual freeze"
        assert records[0]["control_plane"] == "cockpit"
        assert records[0]["controller_session_id"] == "cockpit-session-1"
        assert records[0]["controller_node_id"] == "cockpit-root"
        assert records[0]["lineage_path"] == ["cockpit-root", "worker-result-A"]


class TestBosCliLiveGovernanceRuntimeFlow(CLITestBase):
    def test_governance_apply_action_hits_live_daemon_runtime_and_persists_audit(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "live-governance-root"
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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute("DELETE FROM task_results")
            conn.execute(
                """
                INSERT INTO task_results (
                    task_id, worker_id, success, output, eu_consumed,
                    duration_s, quality_score, error, orchestration_id,
                    orchestration_target, orchestration_goal, control_plane,
                    controller_session_id, controller_node_id, governance_status,
                    governance_history, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "task-live-001",
                    "worker-live-A",
                    1,
                    "hello from live governance runtime",
                    1.5,
                    0.5,
                    0.91,
                    "",
                    "orch-live-001",
                    "live-analysis-worker",
                    "verify daemon runtime governance bridge",
                    "cockpit",
                    "cockpit-session-live",
                    "cockpit-root-live",
                    "ACTIVE",
                    "[]",
                    time.time(),
                ),
            )
            conn.commit()

        daemon_script = tmp_path / "live_governance_daemon.py"
        daemon_script.write_text(
            """from __future__ import annotations
import sys
import uvicorn
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
from nucleus.Z_Microkernel.infrastructure.bos_daemon import swarm as daemon_swarm


class _FakeSwarmManager:
    def apply_governance_action(self, worker_id: str, *, action: str, actor_id: str, reason: str):
        return {
            "worker_id": worker_id,
            "governance_status": action.upper() + "D" if action != "freeze" else "FROZEN",
            "runtime_effect": "reaped" if action in {"freeze", "reclaim"} else "budget_capped",
            "last_action": action.upper(),
            "last_reason": reason,
            "actor_id": actor_id,
            "source": "live-test-daemon",
        }


daemon_swarm._swarm_manager = _FakeSwarmManager()
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""
        )

        daemon = subprocess.Popen(
            [sys.executable, str(daemon_script), str(api_port)],
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            apply_action = self.run_cli_with_env(
                env,
                "governance",
                "apply-action",
                "--task-id",
                "task-live-001",
                "--worker-id",
                "worker-live-A",
                "--action",
                "freeze",
                "--actor-id",
                "governance-core",
                "--reason",
                "live runtime freeze",
                "--json",
                cwd=repo_root,
            )
            apply_output = apply_action.stdout + apply_action.stderr
            assert apply_action.returncode == 0, apply_output
            apply_payload = json.loads(apply_action.stdout)
            assert apply_payload["governance_status"] == "FROZEN"
            assert apply_payload["runtime_effect"] == "reaped"
            assert apply_payload["runtime_governance_status"] == "FROZEN"
            assert apply_payload["last_reason"] == "live runtime freeze"

            audit_after = self.run_cli_with_env(
                env,
                "governance",
                "audit-results",
                "--task-id",
                "task-live-001",
                "--json",
                cwd=repo_root,
            )
            audit_output = audit_after.stdout + audit_after.stderr
            assert audit_after.returncode == 0, audit_output
            records = json.loads(audit_after.stdout)
            assert len(records) == 1
            assert records[0]["governance_status"] == "FROZEN"
            assert records[0]["last_action"] == "FREEZE"
            assert records[0]["last_reason"] == "live runtime freeze"
            assert records[0]["controller_node_id"] == "cockpit-root-live"
            assert records[0]["lineage_path"] == ["cockpit-root-live", "worker-live-A"]
        finally:
            _stop_process(daemon)

    def test_governance_restore_round_trips_runtime_radar_and_audit(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "live-governance-restore-root"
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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute("DELETE FROM task_results")
            conn.execute(
                """
                INSERT INTO task_results (
                    task_id, worker_id, success, output, eu_consumed,
                    duration_s, quality_score, error, orchestration_id,
                    orchestration_target, orchestration_goal, control_plane,
                    controller_session_id, controller_node_id, governance_status,
                    governance_history, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "task-live-restore-001",
                    "worker-live-B",
                    1,
                    "hello from restore governance runtime",
                    1.0,
                    0.25,
                    0.93,
                    "",
                    "orch-live-restore-001",
                    "restore-analysis-worker",
                    "verify restore governance bridge",
                    "cockpit",
                    "cockpit-session-restore",
                    "cockpit-root-restore",
                    "ACTIVE",
                    "[]",
                    time.time(),
                ),
            )
            conn.commit()

        daemon_script = tmp_path / "live_restore_governance_daemon.py"
        daemon_script.write_text(
            """from __future__ import annotations
import sys
import types
import uvicorn
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
from nucleus.Z_Microkernel.infrastructure.bos_daemon import swarm as daemon_swarm


class _FakeSwarmManager:
    def __init__(self) -> None:
        self.handle = types.SimpleNamespace(
            worker_id="worker-live-B",
            state=types.SimpleNamespace(value="ACTIVE"),
            eu_budget=2.0,
            eu_consumed=0.5,
            capabilities=["review", "audit"],
            governance_status="ACTIVE",
            governance_history=[],
            control_plane="cockpit",
            controller_node_id="cockpit-root-restore",
        )

    def list_active(self):
        return [self.handle]

    def apply_governance_action(self, worker_id: str, *, action: str, actor_id: str, reason: str):
        if worker_id != self.handle.worker_id:
            raise RuntimeError(f"unknown worker: {worker_id}")

        action_upper = action.upper()
        if action == "downgrade":
            self.handle.governance_status = "DEGRADED"
            self.handle.state = types.SimpleNamespace(value="STARVING")
            self.handle.eu_budget = 0.5
            runtime_effect = "budget_capped"
        elif action == "restore":
            self.handle.governance_status = "ACTIVE"
            self.handle.state = types.SimpleNamespace(value="ACTIVE")
            self.handle.eu_budget = 2.0
            runtime_effect = "restored"
        else:
            raise RuntimeError(f"unsupported action: {action}")

        self.handle.governance_history.append(
            {
                "action": action_upper,
                "actor_id": actor_id,
                "reason": reason,
            }
        )
        return {
            "worker_id": worker_id,
            "governance_status": self.handle.governance_status,
            "runtime_effect": runtime_effect,
            "last_action": action_upper,
            "last_reason": reason,
            "actor_id": actor_id,
            "source": "live-restore-daemon",
        }


daemon_swarm._swarm_manager = _FakeSwarmManager()
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""
        )

        daemon = subprocess.Popen(
            [sys.executable, str(daemon_script), str(api_port)],
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            downgrade = self.run_cli_with_env(
                env,
                "governance",
                "apply-action",
                "--task-id",
                "task-live-restore-001",
                "--worker-id",
                "worker-live-B",
                "--action",
                "downgrade",
                "--actor-id",
                "governance-core",
                "--reason",
                "safe mode",
                "--json",
                cwd=repo_root,
            )
            downgrade_output = downgrade.stdout + downgrade.stderr
            assert downgrade.returncode == 0, downgrade_output
            downgrade_payload = json.loads(downgrade.stdout)
            assert downgrade_payload["governance_status"] == "DEGRADED"
            assert downgrade_payload["runtime_effect"] == "budget_capped"
            assert downgrade_payload["runtime_governance_status"] == "DEGRADED"

            radar_degraded = self.run_cli_with_env(
                env,
                "call",
                "bos://execution/swarm/radar",
                cwd=repo_root,
            )
            degraded_output = radar_degraded.stdout + radar_degraded.stderr
            assert radar_degraded.returncode == 0, degraded_output
            degraded_radar_payload = json.loads(radar_degraded.stdout)
            degraded_workers = degraded_radar_payload["data"]
            degraded_worker = next(
                worker for worker in degraded_workers if worker["worker_id"] == "worker-live-B"
            )
            assert degraded_worker["governance_status"] == "DEGRADED"
            assert degraded_worker["last_governance_action"] == "DOWNGRADE"
            assert degraded_worker["last_governance_reason"] == "safe mode"
            assert degraded_worker["control_plane"] == "cockpit"
            assert degraded_worker["controller_node_id"] == "cockpit-root-restore"

            audit_degraded = self.run_cli_with_env(
                env,
                "governance",
                "audit-results",
                "--worker-id",
                "worker-live-B",
                "--json",
                cwd=repo_root,
            )
            degraded_audit_output = audit_degraded.stdout + audit_degraded.stderr
            assert audit_degraded.returncode == 0, degraded_audit_output
            degraded_records = json.loads(audit_degraded.stdout)
            assert len(degraded_records) == 1
            assert degraded_records[0]["governance_status"] == "DEGRADED"
            assert degraded_records[0]["last_action"] == "DOWNGRADE"

            restore = self.run_cli_with_env(
                env,
                "governance",
                "apply-action",
                "--task-id",
                "task-live-restore-001",
                "--worker-id",
                "worker-live-B",
                "--action",
                "restore",
                "--actor-id",
                "governance-core",
                "--reason",
                "resume after review",
                "--json",
                cwd=repo_root,
            )
            restore_output = restore.stdout + restore.stderr
            assert restore.returncode == 0, restore_output
            restore_payload = json.loads(restore.stdout)
            assert restore_payload["governance_status"] == "ACTIVE"
            assert restore_payload["runtime_effect"] == "restored"
            assert restore_payload["runtime_governance_status"] == "ACTIVE"

            radar_restored = self.run_cli_with_env(
                env,
                "call",
                "bos://execution/swarm/radar",
                cwd=repo_root,
            )
            restored_output = radar_restored.stdout + radar_restored.stderr
            assert radar_restored.returncode == 0, restored_output
            restored_radar_payload = json.loads(radar_restored.stdout)
            restored_workers = restored_radar_payload["data"]
            restored_worker = next(
                worker for worker in restored_workers if worker["worker_id"] == "worker-live-B"
            )
            assert restored_worker["governance_status"] == "ACTIVE"
            assert restored_worker["last_governance_action"] == "RESTORE"
            assert restored_worker["last_governance_reason"] == "resume after review"
            assert restored_worker["control_plane"] == "cockpit"
            assert restored_worker["controller_node_id"] == "cockpit-root-restore"

            audit_restored = self.run_cli_with_env(
                env,
                "governance",
                "audit-results",
                "--worker-id",
                "worker-live-B",
                "--json",
                cwd=repo_root,
            )
            restored_audit_output = audit_restored.stdout + audit_restored.stderr
            assert audit_restored.returncode == 0, restored_audit_output
            restored_records = json.loads(audit_restored.stdout)
            assert len(restored_records) == 1
            assert restored_records[0]["governance_status"] == "ACTIVE"
            assert restored_records[0]["last_action"] == "RESTORE"
            assert restored_records[0]["last_reason"] == "resume after review"
        finally:
            _stop_process(daemon)

    def test_governance_task_scope_apply_action_hits_live_daemon_runtime_and_audit(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "live-governance-task-batch-root"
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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute("DELETE FROM task_results")
            for worker_id in ("worker-live-batch-A", "worker-live-batch-B"):
                conn.execute(
                    """
                    INSERT INTO task_results (
                        task_id, worker_id, success, output, eu_consumed,
                        duration_s, quality_score, error, orchestration_id,
                        orchestration_target, orchestration_goal, control_plane,
                        controller_session_id, controller_node_id, governance_status,
                        governance_history, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "task-live-batch-001",
                        worker_id,
                        1,
                        "hello from task batch governance runtime",
                        1.0,
                        0.3,
                        0.9,
                        "",
                        f"orch-{worker_id}",
                        "batch-runtime-worker",
                        "verify task-scoped runtime governance bridge",
                        "cockpit",
                        "cockpit-session-batch",
                        "cockpit-root-batch",
                        "ACTIVE",
                        "[]",
                        time.time(),
                    ),
                )
            conn.commit()

        daemon_script = tmp_path / "live_task_batch_governance_daemon.py"
        daemon_script.write_text(
            """from __future__ import annotations
import sys
import types
import uvicorn
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
from nucleus.Z_Microkernel.infrastructure.bos_daemon import swarm as daemon_swarm


class _FakeSwarmManager:
    def __init__(self) -> None:
        self.handles = {
            "worker-live-batch-A": types.SimpleNamespace(
                worker_id="worker-live-batch-A",
                state=types.SimpleNamespace(value="ACTIVE"),
                eu_budget=2.0,
                eu_consumed=0.4,
                capabilities=["review"],
                governance_status="ACTIVE",
                governance_history=[],
                control_plane="cockpit",
                controller_node_id="cockpit-root-batch",
            ),
            "worker-live-batch-B": types.SimpleNamespace(
                worker_id="worker-live-batch-B",
                state=types.SimpleNamespace(value="ACTIVE"),
                eu_budget=2.0,
                eu_consumed=0.4,
                capabilities=["audit"],
                governance_status="ACTIVE",
                governance_history=[],
                control_plane="cockpit",
                controller_node_id="cockpit-root-batch",
            ),
        }

    def list_active(self):
        return list(self.handles.values())

    def apply_governance_action(self, worker_id: str, *, action: str, actor_id: str, reason: str):
        handle = self.handles[worker_id]
        action_upper = action.upper()
        if action == "downgrade":
            handle.governance_status = "DEGRADED"
            handle.state = types.SimpleNamespace(value="STARVING")
            handle.eu_budget = 0.5
            runtime_effect = "budget_capped"
        else:
            raise RuntimeError(f"unsupported action: {action}")
        handle.governance_history.append(
            {"action": action_upper, "actor_id": actor_id, "reason": reason}
        )
        return {
            "worker_id": worker_id,
            "governance_status": handle.governance_status,
            "runtime_effect": runtime_effect,
            "last_action": action_upper,
            "last_reason": reason,
        }


daemon_swarm._swarm_manager = _FakeSwarmManager()
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""
        )

        daemon = subprocess.Popen(
            [sys.executable, str(daemon_script), str(api_port)],
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            apply_action = self.run_cli_with_env(
                env,
                "governance",
                "apply-action",
                "--task-id",
                "task-live-batch-001",
                "--action",
                "downgrade",
                "--actor-id",
                "governance-core",
                "--reason",
                "safe mode",
                "--json",
                cwd=repo_root,
            )
            apply_output = apply_action.stdout + apply_action.stderr
            assert apply_action.returncode == 0, apply_output
            apply_payload = json.loads(apply_action.stdout)
            assert apply_payload["target_scope"] == "task"
            assert apply_payload["affected_count"] == 2
            assert apply_payload["affected_workers"] == [
                "worker-live-batch-A",
                "worker-live-batch-B",
            ]
            assert apply_payload["governance_status"] == "DEGRADED"
            assert apply_payload["runtime_effect"] == "budget_capped"

            radar_after = self.run_cli_with_env(
                env,
                "call",
                "bos://execution/swarm/radar",
                cwd=repo_root,
            )
            radar_output = radar_after.stdout + radar_after.stderr
            assert radar_after.returncode == 0, radar_output
            radar_payload = json.loads(radar_after.stdout)
            radar_workers = {item["worker_id"]: item for item in radar_payload["data"]}
            assert radar_workers["worker-live-batch-A"]["governance_status"] == "DEGRADED"
            assert radar_workers["worker-live-batch-B"]["governance_status"] == "DEGRADED"

            audit_after = self.run_cli_with_env(
                env,
                "governance",
                "audit-results",
                "--task-id",
                "task-live-batch-001",
                "--json",
                cwd=repo_root,
            )
            audit_output = audit_after.stdout + audit_after.stderr
            assert audit_after.returncode == 0, audit_output
            records = json.loads(audit_after.stdout)
            assert len(records) == 2
            assert {record["worker_id"] for record in records} == {
                "worker-live-batch-A",
                "worker-live-batch-B",
            }
            assert {record["governance_status"] for record in records} == {"DEGRADED"}
            assert {record["last_action"] for record in records} == {"DOWNGRADE"}
            assert {record["last_reason"] for record in records} == {"safe mode"}
        finally:
            _stop_process(daemon)

    def test_governance_task_scope_restore_partial_recovery_round_trips_runtime_and_audit(
        self,
        tmp_path: Path,
        unused_tcp_port_factory,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        bos_root = tmp_path / "live-governance-task-restore-partial-root"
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
                    orchestration_id TEXT NOT NULL DEFAULT '',
                    orchestration_target TEXT NOT NULL DEFAULT '',
                    orchestration_goal TEXT NOT NULL DEFAULT '',
                    control_plane TEXT NOT NULL DEFAULT '',
                    controller_session_id TEXT NOT NULL DEFAULT '',
                    controller_node_id TEXT NOT NULL DEFAULT '',
                    governance_status TEXT NOT NULL DEFAULT '',
                    governance_history TEXT NOT NULL DEFAULT '[]',
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute("DELETE FROM task_results")
            for worker_id in ("worker-live-restore-A", "worker-live-restore-B", "worker-live-restore-C"):
                conn.execute(
                    """
                    INSERT INTO task_results (
                        task_id, worker_id, success, output, eu_consumed,
                        duration_s, quality_score, error, orchestration_id,
                        orchestration_target, orchestration_goal, control_plane,
                        controller_session_id, controller_node_id, governance_status,
                        governance_history, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "task-live-restore-partial-001",
                        worker_id,
                        1,
                        "hello from task batch partial restore runtime",
                        1.0,
                        0.3,
                        0.9,
                        "",
                        f"orch-{worker_id}",
                        "batch-restore-runtime-worker",
                        "verify task-scoped partial restore bridge",
                        "cockpit",
                        "cockpit-session-restore-batch",
                        "cockpit-root-restore-batch",
                        "DEGRADED",
                        json.dumps(
                            [
                                {
                                    "action": "DOWNGRADE",
                                    "actor_id": "governance-core",
                                    "reason": "safe mode",
                                }
                            ]
                        ),
                        time.time(),
                    ),
                )
            conn.commit()

        daemon_script = tmp_path / "live_task_batch_restore_governance_daemon.py"
        daemon_script.write_text(
            """from __future__ import annotations
import sys
import types
import uvicorn
from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app
from nucleus.Z_Microkernel.infrastructure.bos_daemon import swarm as daemon_swarm


class _FakeSwarmManager:
    def __init__(self) -> None:
        self.handles = {
            "worker-live-restore-A": types.SimpleNamespace(
                worker_id="worker-live-restore-A",
                state=types.SimpleNamespace(value="STARVING"),
                eu_budget=0.5,
                eu_consumed=0.4,
                capabilities=["review"],
                governance_status="DEGRADED",
                governance_history=[
                    {"action": "DOWNGRADE", "actor_id": "governance-core", "reason": "safe mode"}
                ],
                control_plane="cockpit",
                controller_node_id="cockpit-root-restore-batch",
            ),
            "worker-live-restore-C": types.SimpleNamespace(
                worker_id="worker-live-restore-C",
                state=types.SimpleNamespace(value="STARVING"),
                eu_budget=0.5,
                eu_consumed=0.4,
                capabilities=["audit"],
                governance_status="DEGRADED",
                governance_history=[
                    {"action": "DOWNGRADE", "actor_id": "governance-core", "reason": "safe mode"}
                ],
                control_plane="cockpit",
                controller_node_id="cockpit-root-restore-batch",
            ),
        }

    def list_active(self):
        return list(self.handles.values())

    def apply_governance_action(self, worker_id: str, *, action: str, actor_id: str, reason: str):
        if worker_id == "worker-live-restore-C":
            raise RuntimeError("restore channel broken")
        handle = self.handles[worker_id]
        action_upper = action.upper()
        if action != "restore":
            raise RuntimeError(f"unsupported action: {action}")
        handle.governance_status = "ACTIVE"
        handle.state = types.SimpleNamespace(value="ACTIVE")
        handle.eu_budget = 2.0
        handle.governance_history.append(
            {"action": action_upper, "actor_id": actor_id, "reason": reason}
        )
        return {
            "worker_id": worker_id,
            "governance_status": "ACTIVE",
            "runtime_effect": "restored",
            "last_action": action_upper,
            "last_reason": reason,
        }


daemon_swarm._swarm_manager = _FakeSwarmManager()
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]), log_level="warning")
"""
        )

        daemon = subprocess.Popen(
            [sys.executable, str(daemon_script), str(api_port)],
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            apply_action = self.run_cli_with_env(
                env,
                "governance",
                "apply-action",
                "--task-id",
                "task-live-restore-partial-001",
                "--action",
                "restore",
                "--actor-id",
                "governance-core",
                "--reason",
                "resume after review",
                "--json",
                cwd=repo_root,
            )
            apply_output = apply_action.stdout + apply_action.stderr
            assert apply_action.returncode == 0, apply_output
            apply_payload = json.loads(apply_action.stdout)
            assert apply_payload["target_scope"] == "task"
            assert apply_payload["total_workers"] == 3
            assert apply_payload["affected_count"] == 1
            assert apply_payload["affected_workers"] == ["worker-live-restore-A"]
            assert apply_payload["skipped_workers"] == ["worker-live-restore-B"]
            assert apply_payload["failed_workers"] == [
                {"worker_id": "worker-live-restore-C", "message": "restore channel broken"}
            ]
            assert apply_payload["partial_failure"] is True
            assert apply_payload["governance_status"] == "ACTIVE"
            assert apply_payload["runtime_effect"] == "partial_failure"

            radar_after = self.run_cli_with_env(
                env,
                "call",
                "bos://execution/swarm/radar",
                cwd=repo_root,
            )
            radar_output = radar_after.stdout + radar_after.stderr
            assert radar_after.returncode == 0, radar_output
            radar_payload = json.loads(radar_after.stdout)
            radar_workers = {item["worker_id"]: item for item in radar_payload["data"]}
            assert radar_workers["worker-live-restore-A"]["governance_status"] == "ACTIVE"
            assert radar_workers["worker-live-restore-C"]["governance_status"] == "DEGRADED"

            audit_after = self.run_cli_with_env(
                env,
                "governance",
                "audit-results",
                "--task-id",
                "task-live-restore-partial-001",
                "--json",
                cwd=repo_root,
            )
            audit_output = audit_after.stdout + audit_after.stderr
            assert audit_after.returncode == 0, audit_output
            records = {record["worker_id"]: record for record in json.loads(audit_after.stdout)}
            assert records["worker-live-restore-A"]["governance_status"] == "ACTIVE"
            assert records["worker-live-restore-A"]["last_action"] == "RESTORE"
            assert records["worker-live-restore-B"]["governance_status"] == "DEGRADED"
            assert records["worker-live-restore-B"]["last_action"] == "DOWNGRADE"
            assert records["worker-live-restore-C"]["governance_status"] == "DEGRADED"
            assert records["worker-live-restore-C"]["last_action"] == "DOWNGRADE"
        finally:
            _stop_process(daemon)


_DEMO_SCRIPT = Path(__file__).resolve().parents[2] / "demos" / "examples" / "cli_mock_hello_world.py"


class TestBosCliMockHelloWorldDemo(CLITestBase):
    @pytest.mark.skipif(
        not _DEMO_SCRIPT.exists(),
        reason="docs/archive/legacy_20260428/demos/examples/cli_mock_hello_world.py not present in tree",
    )
    def test_mock_hello_world_demo_runs_end_to_end(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        result = subprocess.run(
            [sys.executable, "docs/archive/legacy_20260428/demos/examples/cli_mock_hello_world.py"],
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
