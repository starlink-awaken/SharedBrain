"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guards bootstrap entrypoints against ad-hoc sys.path patch logic.
Authority: bin/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_cli_main_uses_shared_bootstrap_helper() -> None:
    content = (PROJECT_ROOT / "bin/bos_cli/main.py").read_text(encoding="utf-8")

    assert "ensure_project_root_on_sys_path" in content
    assert "_sys.path.insert" not in content


def test_daemon_shims_use_local_bootstrap_helper() -> None:
    bootstrap = PROJECT_ROOT / "bin/bos_daemon/bootstrap.py"
    assert bootstrap.exists()

    bootstrap_content = bootstrap.read_text(encoding="utf-8")
    assert "def ensure_project_root_on_sys_path" in bootstrap_content

    for relative_path in (
        "bin/bos_daemon/main.py",
        "bin/bos_daemon/swarm_standby.py",
    ):
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "ensure_project_root_on_sys_path" in content, relative_path
        assert "_sys.path.insert" not in content, relative_path


def test_ops_script_uses_local_bootstrap_helper() -> None:
    bootstrap = PROJECT_ROOT / "bin/ops/bootstrap.py"
    assert bootstrap.exists()

    bootstrap_content = bootstrap.read_text(encoding="utf-8")
    assert "def ensure_project_root_on_sys_path" in bootstrap_content

    content = (PROJECT_ROOT / "bin/ops/start_passive_workers.py").read_text(encoding="utf-8")
    assert "from bin.ops.bootstrap import ensure_project_root_on_sys_path" in content
    assert '_runpy.run_module("bin.ops.start_passive_workers"' in content
    assert "sys.path.append(" not in content
