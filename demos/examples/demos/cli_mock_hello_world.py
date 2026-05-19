from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli Mock Hello World ≡ CLI
# 内涵 ≝ {Cli, Mock, Hello, World}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, CliMockHelloWorld)}
# 功能 ⊢ {Cli_Mock, Mock_Hello, Hello_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: demo
# status: active
# ---

import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from socket import socket


def _free_port() -> int:
    with socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _resolve_repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "bin" / "bos_cli" / "main.py").exists():
            return parent
    raise RuntimeError("Could not locate repository root for CLI demo")


def _run_cli(repo_root: Path, env: dict[str, str], *args: str) -> str:
    env = env.copy()
    env.setdefault("BOS_NON_INTERACTIVE", "1")
    result = subprocess.run(
        [sys.executable, "-m", "bin.bos_cli.main", *args],
        cwd=str(repo_root),
        env=env,
        capture_output=True,
        text=True,
    )
    output = result.stdout + result.stderr
    if result.returncode != 0:
        raise RuntimeError(f"CLI command failed: {' '.join(args)}\n{output}")
    return output


def _wait_for_health(url: str, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    last_error: OSError | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/health", timeout=0.5) as response:
                if response.status == 200:
                    return
        except OSError as exc:
            last_error = exc
            time.sleep(0.2)
    raise RuntimeError(f"Daemon did not become healthy at {url}: {last_error}")


def _stop_process(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def _seed_mock_result(db_path: Path, task_id: str) -> None:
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
        conn.execute(
            """
            INSERT INTO task_results (
                task_id, worker_id, success, output, eu_consumed,
                duration_s, quality_score, error, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task_id,
                "mock-worker",
                1,
                "hello from mock worker",
                1.0,
                0.1,
                0.99,
                "",
                time.time(),
            ),
        )
        conn.commit()


def main() -> int:
    repo_root = _resolve_repo_root()
    api_port = _free_port()
    daemon_url = f"http://127.0.0.1:{api_port}"

    with tempfile.TemporaryDirectory(prefix="bos-cli-demo-") as tmp_dir:
        bos_root = Path(tmp_dir) / "bos-root"
        bos_root.mkdir()

        env = {
            **dict(os.environ),
            "BOS_ROOT": str(bos_root),
            "BOS_API_PORT": str(api_port),
            "BOS_DAEMON_URL": daemon_url,
            "PYTHONPATH": str(repo_root),
            "TERM": "dumb",
        }

        print("== CLI mock hello-world ==")
        print(f"BOS_ROOT: {bos_root}")

        init_output = _run_cli(repo_root, env, "init")
        print(init_output.strip())

        daemon = subprocess.Popen(
            [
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
            ],
            cwd=str(repo_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_for_health(daemon_url)

            submit_output = _run_cli(
                repo_root,
                env,
                "task",
                "submit",
                "--intent",
                "hello world demo",
                "--yes",
            )
            print(submit_output.strip())

            task_id_match = re.search(r"Task ID:\s*(VIS-[A-Z0-9]+)", submit_output)
            if task_id_match is None:
                raise RuntimeError(f"Could not parse task id from submit output:\n{submit_output}")
            task_id = task_id_match.group(1)
            print(f"Task ID: {task_id}")

            status_output = _run_cli(repo_root, env, "task", "status", task_id)
            print(status_output.strip())

            db_path = bos_root / "data" / "db" / "organs" / "execution" / "tasks.db"
            _seed_mock_result(db_path, task_id)

            results_list_output = _run_cli(repo_root, env, "results", "list")
            print(results_list_output.strip())

            results_show_output = _run_cli(repo_root, env, "results", "show", task_id)
            print(results_show_output.strip())
        finally:
            _stop_process(daemon)

    print("CLI mock hello-world completed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
