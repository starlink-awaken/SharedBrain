"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROOT_RUNTIME_ARTIFACTS = (
    ":memory:",
    "messages.db",
    ".bos_daemon.pid",
)
RUNTIME_DB_FALLBACK_FILES = (
    "start_worker.py",
    "bin/ops/start_passive_workers.py",
    "bin/examples/run_metabolism_demo.py",
    "bin/examples/run_e2e_synapse_swarm.py",
    "bin/examples/run_sensor_worker_demo.py",
    "bin/examples/run_hitl_worker_demo.py",
    "bin/examples/run_internal_llm_worker_demo.py",
    "nucleus/Z-Microkernel/mesh/protocols/bos_agent_router_bridge.py",
    "organs/D-Execution/organs/message_janitor.py",
    "organs/D-Execution/organs/distributed_message_janitor.py",
)
RUNTIME_DB_FALLBACK_FILES = (
    "start_worker.py",
    "bin/ops/start_passive_workers.py",
    "bin/examples/run_metabolism_demo.py",
    "bin/examples/run_e2e_synapse_swarm.py",
    "bin/examples/run_sensor_worker_demo.py",
    "bin/examples/run_hitl_worker_demo.py",
    "bin/examples/run_internal_llm_worker_demo.py",
    "organs/D-Execution/organs/message_janitor.py",
    "organs/D-Execution/organs/distributed_message_janitor.py",
)


def _run_git(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=PROJECT_ROOT,
        input=stdin,
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )


def test_root_runtime_artifacts_are_ignored_by_git() -> None:
    for path in ROOT_RUNTIME_ARTIFACTS:
        result = _run_git("check-ignore", "-v", "--stdin", stdin=f"{path}\n")
        assert result.returncode == 0, f"{path} should be ignored\nSTDERR:\n{result.stderr}"
        assert path in result.stdout, result.stdout


def test_root_runtime_artifacts_are_not_tracked() -> None:
    result = _run_git("ls-files", "--", *ROOT_RUNTIME_ARTIFACTS)
    tracked = [line for line in result.stdout.splitlines() if line]
    assert tracked == [], f"runtime artifacts must stay untracked: {tracked}"


def test_runtime_scripts_do_not_hardcode_root_runtime_dbs() -> None:
    offenders: dict[str, list[str]] = {}
    banned_snippets = (
        'os.path.join(BOS_ROOT, "registry.db")',
        'os.path.join(BOS_ROOT, "messages.db")',
        'os.path.join(BOS_ROOT, "organs", "D-Execution", "data")',
        'os.environ["BOS_MESSAGES_DB"]',
    )

    for rel_path in RUNTIME_DB_FALLBACK_FILES:
        text = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8")
        hits = [snippet for snippet in banned_snippets if snippet in text]
        if hits:
            offenders[rel_path] = hits

    assert offenders == {}, f"runtime DBs must not fall back to repo root: {offenders}"


def test_runtime_scripts_do_not_hardcode_root_runtime_dbs() -> None:
    offenders: dict[str, list[str]] = {}
    banned_snippets = (
        'os.path.join(BOS_ROOT, "registry.db")',
        'os.path.join(BOS_ROOT, "messages.db")',
        'os.environ["BOS_MESSAGES_DB"]',
    )

    for rel_path in RUNTIME_DB_FALLBACK_FILES:
        text = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8")
        hits = [snippet for snippet in banned_snippets if snippet in text]
        if hits:
            offenders[rel_path] = hits

    assert offenders == {}, f"runtime DBs must not fall back to repo root: {offenders}"
