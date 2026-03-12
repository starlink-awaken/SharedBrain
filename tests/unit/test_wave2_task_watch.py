"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_args(**kwargs):
    """Create a minimal argparse.Namespace-like object."""
    args = MagicMock()
    for k, v in kwargs.items():
        setattr(args, k, v)
    # Provide sane defaults for common attrs
    if not hasattr(args, "all") or args.all is MagicMock():
        args.all = False
    if not hasattr(args, "follow") or args.follow is MagicMock():
        args.follow = False
    return args


def _write_task(tasks_dir: Path, task_id: str, **fields) -> Path:
    """Write a task JSON file and return its path."""
    data = {
        "task_id": task_id,
        "status": "running",
        "domain": "D-Test",
        "created_at": "2025-01-01T00:00:00Z",
        "summary": f"Task {task_id}",
        **fields,
    }
    f = tasks_dir / f"{task_id}.json"
    f.write_text(json.dumps(data))
    return f


# ---------------------------------------------------------------------------
# Tests — handle_task_list
# ---------------------------------------------------------------------------


class TestHandleTaskList:

    def test_task_list_empty_dir_graceful(self, tmp_path, monkeypatch, capsys):
        """handle_task_list with an empty/missing tasks dir must print graceful message."""
        import bin.bos_cli.task_watch as tw

        # Point module at non-existent tasks dir
        monkeypatch.setattr(tw, "TASKS_DIR", tmp_path / "nonexistent")

        tw.handle_task_list(_make_args(all=False))

        out = capsys.readouterr().out
        assert "No tasks recorded yet." in out

    def test_task_list_reads_json_files(self, tmp_path, monkeypatch, capsys):
        """handle_task_list must read and display tasks from JSON files."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        _write_task(tasks_dir, "abc-001", summary="Do the thing")
        _write_task(tasks_dir, "abc-002", summary="Do another thing")

        tw.handle_task_list(_make_args(all=False))

        out = capsys.readouterr().out
        assert "abc-001" in out
        assert "abc-002" in out

    def test_task_list_output_contains_task_id(self, tmp_path, monkeypatch, capsys):
        """Output must include task_id field from each JSON file."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        _write_task(tasks_dir, "unique-task-xyz", summary="Unique summary")

        tw.handle_task_list(_make_args(all=False))

        out = capsys.readouterr().out
        assert "unique-task-xyz" in out

    def test_task_list_filters_private_by_default(self, tmp_path, monkeypatch, capsys):
        """Private tasks must be hidden unless --all is passed."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        _write_task(tasks_dir, "pub-001", scope="shared")
        _write_task(tasks_dir, "prv-001", scope="private")

        tw.handle_task_list(_make_args(all=False))

        out = capsys.readouterr().out
        assert "pub-001" in out
        assert "prv-001" not in out

    def test_task_list_shows_private_with_all_flag(self, tmp_path, monkeypatch, capsys):
        """Private tasks must appear when --all is set, with audit notice."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        _write_task(tasks_dir, "prv-002", scope="private", summary="Secret task")

        tw.handle_task_list(_make_args(all=True))

        out = capsys.readouterr().out
        assert "prv-002" in out
        assert "Audit notice" in out or "audit" in out.lower()


# ---------------------------------------------------------------------------
# Tests — handle_task_watch
# ---------------------------------------------------------------------------


class TestHandleTaskWatch:

    def test_task_watch_nonexistent_id_graceful(self, tmp_path, monkeypatch, capsys):
        """Watching a non-existent task_id must print a clear error, not raise."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        tw.handle_task_watch(_make_args(task_id="does-not-exist", follow=False))

        out = capsys.readouterr().out
        assert "not found" in out.lower() or "does-not-exist" in out

    def test_task_watch_reads_json_status(self, tmp_path, monkeypatch, capsys):
        """handle_task_watch must read status from the task JSON file."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        _write_task(tasks_dir, "watch-001", status="done")

        tw.handle_task_watch(_make_args(task_id="watch-001", follow=False))

        out = capsys.readouterr().out
        assert "done" in out

    def test_task_watch_timeout_stops_polling(self, tmp_path, monkeypatch, capsys):
        """Watching a running task without --follow must stop after max polls."""
        import bin.bos_cli.task_watch as tw

        tasks_dir = tmp_path / "tasks"
        tasks_dir.mkdir()
        monkeypatch.setattr(tw, "TASKS_DIR", tasks_dir)

        # Task stays in "running" — watch should timeout
        _write_task(tasks_dir, "running-task", status="running")

        # Patch time.sleep to avoid 30-second wait in tests
        with patch("bin.bos_cli.task_watch.time") as mock_time:
            mock_time.sleep = MagicMock()
            mock_time.strftime = __import__("time").strftime
            tw.handle_task_watch(_make_args(task_id="running-task", follow=False))

        out = capsys.readouterr().out
        # Must have printed either timeout message or status update
        assert "running" in out or "timeout" in out.lower() or "Watch" in out

    def test_task_watch_missing_tasks_dir_graceful(self, tmp_path, monkeypatch, capsys):
        """handle_task_watch with no tasks dir must print a clear message."""
        import bin.bos_cli.task_watch as tw

        monkeypatch.setattr(tw, "TASKS_DIR", tmp_path / "nonexistent")

        tw.handle_task_watch(_make_args(task_id="some-task", follow=False))

        out = capsys.readouterr().out
        assert len(out.strip()) > 0  # must say something


# ---------------------------------------------------------------------------
# Tests — register_task_parser
# ---------------------------------------------------------------------------


class TestRegisterTaskParser:

    def test_register_task_parser_registers_command(self):
        """register_task_parser must add a 'task' subcommand to the parser."""
        from bin.bos_cli.task_watch import register_task_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")

        register_task_parser(subparsers)

        # 'task' must be a known choice
        choices = subparsers.choices
        assert (
            "task" in choices
        ), f"Expected 'task' in subparser choices, got: {list(choices.keys())}"

    def test_task_list_register_has_func(self):
        """The 'list' sub-subparser registered by register_task_parser must have func set."""
        from bin.bos_cli.task_watch import handle_task_list, register_task_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")
        register_task_parser(subparsers)

        # Parse a 'task list' invocation and verify func
        args = root_parser.parse_args(["task", "list"])
        assert hasattr(args, "func"), "args.func must be set by set_defaults"
        assert args.func is handle_task_list

    def test_task_watch_register_has_func(self):
        """The 'watch' sub-subparser registered by register_task_parser must have func set."""
        from bin.bos_cli.task_watch import handle_task_watch, register_task_parser

        root_parser = argparse.ArgumentParser()
        subparsers = root_parser.add_subparsers(dest="command")
        register_task_parser(subparsers)

        args = root_parser.parse_args(["task", "watch", "my-task-id"])
        assert hasattr(args, "func"), "args.func must be set by set_defaults"
        assert args.func is handle_task_watch
        assert args.task_id == "my-task-id"
