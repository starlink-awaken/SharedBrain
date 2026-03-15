"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Unit tests for CLI UX improvements — role browser, capability guidance, bos results.
---
"""
from __future__ import annotations

# =============================================================================
# Tests for:
#   A1 — bos possess --list  (role browser)
#   A2 — post-possession capability guidance panel
#   A3 — bos results list / bos results show
# =============================================================================
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

from bin.bos_cli.main import (
    DaemonConnectionError,
    _cap_to_commands,
    _parse_role_meta,
    _print_capability_guidance,
    _scan_role_files,
    handle_health,
    handle_results_list,
    handle_results_show,
    handle_status,
    handle_vision,
    main,
)

# ===========================================================================
# A1 — _scan_role_files
# ===========================================================================


class TestScanRoleFiles:
    def test_returns_empty_list_when_no_dirs_exist(self, tmp_path):
        result = _scan_role_files(str(tmp_path))
        assert result == []

    def test_finds_yaml_in_roles_dir(self, tmp_path):
        roles_dir = tmp_path / "roles"
        roles_dir.mkdir()
        (roles_dir / "analyst.yaml").write_text("identity:\n  role_id: analyst\n")
        result = _scan_role_files(str(tmp_path))
        assert any("analyst.yaml" in p for p in result)

    def test_finds_yml_extension(self, tmp_path):
        roles_dir = tmp_path / "roles"
        roles_dir.mkdir()
        (roles_dir / "trader.yml").write_text("identity:\n  role_id: trader\n")
        result = _scan_role_files(str(tmp_path))
        assert any("trader.yml" in p for p in result)

    def test_finds_files_in_config_roles(self, tmp_path):
        config_roles = tmp_path / "config" / "roles"
        config_roles.mkdir(parents=True)
        (config_roles / "researcher.yaml").write_text("identity:\n  role_id: researcher\n")
        result = _scan_role_files(str(tmp_path))
        assert any("researcher.yaml" in p for p in result)

    def test_finds_files_in_data_roles(self, tmp_path):
        data_roles = tmp_path / "data" / "roles"
        data_roles.mkdir(parents=True)
        (data_roles / "builder.yaml").write_text("identity:\n  role_id: builder\n")
        result = _scan_role_files(str(tmp_path))
        assert any("builder.yaml" in p for p in result)

    def test_deduplicates_results(self, tmp_path):
        roles_dir = tmp_path / "roles"
        roles_dir.mkdir()
        (roles_dir / "solo.yaml").write_text("identity:\n  role_id: solo\n")
        result = _scan_role_files(str(tmp_path))
        # Paths should appear only once
        normalized = [os.path.normpath(p) for p in result]
        assert len(normalized) == len(set(normalized))

    def test_scans_subdirectories_recursively(self, tmp_path):
        subdir = tmp_path / "roles" / "sub"
        subdir.mkdir(parents=True)
        (subdir / "nested.yaml").write_text("identity:\n  role_id: nested\n")
        result = _scan_role_files(str(tmp_path))
        assert any("nested.yaml" in p for p in result)


# ===========================================================================
# A1 — _parse_role_meta
# ===========================================================================


class TestParseRoleMeta:
    def test_extracts_role_id(self, tmp_path):
        f = tmp_path / "analyst.yaml"
        f.write_text("identity:\n  role_id: analyst_001\ncapabilities: []\nconstraints: []\n")
        meta = _parse_role_meta(str(f))
        assert meta["role_id"] == "analyst_001"

    def test_extracts_persona(self, tmp_path):
        f = tmp_path / "trader.yaml"
        f.write_text("identity:\n  role_id: trader\n  persona: Market Trader\n")
        meta = _parse_role_meta(str(f))
        assert meta["persona"] == "Market Trader"

    def test_extracts_capabilities_list(self, tmp_path):
        f = tmp_path / "cap.yaml"
        f.write_text("identity:\n  role_id: cap\ncapabilities:\n  - market_data\n  - analysis\n")
        meta = _parse_role_meta(str(f))
        assert "market_data" in meta["capabilities"]
        assert "analysis" in meta["capabilities"]

    def test_extracts_capabilities_dict(self, tmp_path):
        f = tmp_path / "cap_dict.yaml"
        f.write_text("identity:\n  role_id: capd\ncapabilities:\n  market_data: true\n  analysis: true\n")
        meta = _parse_role_meta(str(f))
        assert "market_data" in meta["capabilities"]

    def test_extracts_constraints(self, tmp_path):
        f = tmp_path / "con.yaml"
        f.write_text("identity:\n  role_id: con\nconstraints:\n  - no_external_calls\n")
        meta = _parse_role_meta(str(f))
        assert "no_external_calls" in meta["constraints"]

    def test_extracts_ttl(self, tmp_path):
        f = tmp_path / "ttl.yaml"
        f.write_text("identity:\n  role_id: ttl\n  ttl: 3600\n")
        meta = _parse_role_meta(str(f))
        assert meta["ttl"] == "3600"

    def test_defaults_on_missing_identity(self, tmp_path):
        f = tmp_path / "bare.yaml"
        f.write_text("some_key: some_value\n")
        meta = _parse_role_meta(str(f))
        assert meta["role_id"] == "bare"  # falls back to filename stem
        assert meta["capabilities"] == []

    def test_graceful_on_invalid_yaml(self, tmp_path):
        f = tmp_path / "bad.yaml"
        f.write_text(": [invalid: yaml:\n")
        meta = _parse_role_meta(str(f))
        assert isinstance(meta, dict)
        assert "role_id" in meta

    def test_path_preserved_in_result(self, tmp_path):
        f = tmp_path / "path_check.yaml"
        f.write_text("identity:\n  role_id: pc\n")
        meta = _parse_role_meta(str(f))
        assert meta["path"] == str(f)


# ===========================================================================
# A2 — _cap_to_commands
# ===========================================================================


class TestCapToCommands:
    def test_always_includes_base_commands(self):
        cmds = _cap_to_commands([], "any_role")
        assert any("task submit" in c for c in cmds)
        assert any("swarm radar" in c for c in cmds)
        assert any("unpossess" in c for c in cmds)

    def test_market_data_adds_market_command(self):
        cmds = _cap_to_commands(["market_data", "analysis"], "trader")
        assert any("market" in c.lower() for c in cmds)

    def test_memory_capability_adds_memory_command(self):
        cmds = _cap_to_commands(["memory", "recall"], "archivist")
        assert any("memory" in c for c in cmds)

    def test_swarm_capability_adds_swarm_command(self):
        cmds = _cap_to_commands(["swarm", "execute"], "executor")
        assert any("swarm" in c.lower() or "task submit" in c for c in cmds)

    def test_returns_at_most_four_commands(self):
        cmds = _cap_to_commands(["market_data", "memory", "swarm", "code"], "multi")
        assert len(cmds) <= 4

    def test_code_capability_adds_code_command(self):
        cmds = _cap_to_commands(["code", "develop"], "developer")
        assert any("code" in c.lower() or "write" in c.lower() for c in cmds)


# ===========================================================================
# A2 — _print_capability_guidance
# ===========================================================================


class TestPrintCapabilityGuidance:
    def test_prints_panel_without_error(self, capsys):
        with patch("bin.bos_cli.main.console") as mock_console:
            mock_console.print = MagicMock()
            _print_capability_guidance(
                role_id="analyst_001",
                caps=["market_data", "analysis"],
                constraints=["no_external_calls"],
                session_id="abcdef123456789",
                ttl="3600",
            )
            mock_console.print.assert_called_once()

    def test_panel_title_contains_role_id(self):
        panels_printed = []
        with patch("bin.bos_cli.main.console") as mock_console:
            mock_console.print = lambda obj, **kw: panels_printed.append(obj)
            _print_capability_guidance(
                role_id="my_special_role",
                caps=[],
                constraints=[],
                session_id="sess123",
            )
        # The panel title should mention the role_id
        assert any("my_special_role" in str(getattr(p, "title", p)) for p in panels_printed)

    def test_session_id_truncated_to_12_chars(self):
        panels_printed = []
        with patch("bin.bos_cli.main.console") as mock_console:
            mock_console.print = lambda obj, **kw: panels_printed.append(obj)
            _print_capability_guidance(
                role_id="r",
                caps=[],
                constraints=[],
                session_id="ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            )
        # Panel renderable should contain the first 12 chars of session_id
        def _render_str(obj):
            return str(getattr(obj, "renderable", obj))
        combined = " ".join(_render_str(p) for p in panels_printed)
        assert "ABCDEFGHIJKL" in combined

    def test_handles_empty_caps_and_constraints(self):
        """Should not raise when caps/constraints are empty."""
        with patch("bin.bos_cli.main.console") as mock_console:
            mock_console.print = MagicMock()
            _print_capability_guidance("r", [], [], "sess")  # no exception


# ===========================================================================
# A1 — bos possess --list integration
# ===========================================================================


class TestPossessListFlag:
    def test_list_flag_shows_no_files_message(self, tmp_path):
        """When no role files exist, print helpful message."""
        messages = []
        with (
            patch("bin.bos_cli.main.console") as mock_console,
            patch("bin.bos_cli.main.print_info", side_effect=messages.append),
            patch.dict(os.environ, {"BOS_ROOT": str(tmp_path)}),
            patch("sys.argv", ["bos", "possess", "--list"]),
        ):
            mock_console.print = MagicMock()
            main()
        assert any("No soul files found" in m for m in messages)

    def test_list_flag_scans_roles_dir(self, tmp_path):
        """When role files exist, _interactive_role_select is called."""
        roles_dir = tmp_path / "roles"
        roles_dir.mkdir()
        soul_file = roles_dir / "analyst.yaml"
        soul_file.write_text("identity:\n  role_id: analyst_001\n")

        with (
            patch("bin.bos_cli.main._interactive_role_select", return_value=None) as mock_sel,
            patch.dict(os.environ, {"BOS_ROOT": str(tmp_path)}),
            patch("sys.argv", ["bos", "possess", "--list"]),
        ):
            main()
        mock_sel.assert_called_once()
        # The list passed to the selector should contain our file
        args_passed = mock_sel.call_args[0][0]
        assert any("analyst.yaml" in p for p in args_passed)


# ===========================================================================
# A3 — handle_results_list
# ===========================================================================


class TestHandleResultsList:
    def _make_args(self):
        args = MagicMock()
        return args

    def test_shows_no_results_message_when_empty(self):
        messages = []
        with (
            patch("bin.bos_cli.main.bos_call", side_effect=Exception("unreachable")),
            patch("bin.bos_cli.main.print_info", side_effect=messages.append),
        ):
            handle_results_list(self._make_args())
        assert any("No results yet" in m for m in messages)

    def test_displays_table_with_results(self):
        fake_results = [
            {
                "task_id": "task-001",
                "worker_id": "worker-A",
                "success": True,
                "quality_score": 0.95,
                "eu_consumed": "2024-01-01",
            }
        ]
        tables_printed = []
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
        ):
            mock_console.print = lambda obj, **kw: tables_printed.append(obj)
            handle_results_list(self._make_args())
        assert len(tables_printed) == 1

    def test_falls_back_to_result_bus_on_daemon_failure(self):
        """When bos_call raises, attempts ResultBus fallback."""
        fake_rb = MagicMock()
        fake_rb.list_results.return_value = []
        with (
            patch("bin.bos_cli.main.bos_call", side_effect=Exception("offline")),
            patch.dict(
                sys.modules,
                {
                    "organs.D_Execution.organs.engine.result_bus": MagicMock(
                        ResultBus=MagicMock(return_value=fake_rb)
                    )
                },
            ),
            patch("bin.bos_cli.main.print_info"),
        ):
            handle_results_list(self._make_args())
        fake_rb.list_results.assert_called_once()

    def test_handles_result_without_quality_score(self):
        """Results missing quality_score should not raise."""
        fake_results = [
            {"task_id": "task-002", "worker_id": "worker-B", "success": False}
        ]
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
        ):
            mock_console.print = MagicMock()
            handle_results_list(self._make_args())  # no exception


# ===========================================================================
# A3 — handle_results_show
# ===========================================================================


class TestHandleResultsShow:
    def _make_args(self, task_id="task-999"):
        args = MagicMock()
        args.task_id = task_id
        return args

    def test_shows_error_when_task_not_found(self):
        errors = []
        with (
            patch("bin.bos_cli.main.bos_call", side_effect=Exception("offline")),
            patch("bin.bos_cli.main.print_error", side_effect=errors.append),
            patch("bin.bos_cli.main.print_info"),
        ):
            handle_results_show(self._make_args("nonexistent-task"))
        assert any("nonexistent-task" in e for e in errors)

    def test_displays_panel_for_matching_task(self):
        fake_results = [
            {
                "task_id": "task-001",
                "worker_id": "worker-A",
                "success": True,
                "quality_score": 0.9,
                "output": "Task completed successfully",
                "duration_s": 1.5,
                "eu_consumed": 0.3,
            }
        ]
        panels = []
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
        ):
            mock_console.print = lambda obj, **kw: panels.append(obj)
            handle_results_show(self._make_args("task-001"))
        assert len(panels) == 4  # report panel + label + content + trailing newline/spacer

    def test_filters_by_task_id(self):
        fake_results = [
            {"task_id": "task-001", "output": "First"},
            {"task_id": "task-002", "output": "Second"},
        ]
        panels = []
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
        ):
            mock_console.print = lambda obj, **kw: panels.append(obj)
            handle_results_show(self._make_args("task-001"))
        # Panel renderable should contain "First" but not "Second"
        def _render_str(obj):
            return str(getattr(obj, "renderable", obj))
        combined = " ".join(_render_str(p) for p in panels)
        assert "First" in combined
        assert "Second" not in combined

    def test_handles_dict_output_as_json(self):
        """dict output should be serialised as JSON, not crash."""
        fake_results = [
            {
                "task_id": "task-dict",
                "output": {"key": "value", "nested": [1, 2, 3]},
                "success": True,
            }
        ]
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
        ):
            mock_console.print = MagicMock()
            handle_results_show(self._make_args("task-dict"))  # no exception

    def test_results_show_via_cli_dispatch(self, tmp_path):
        """End-to-end: bos results show <task_id> dispatches correctly."""
        fake_results = [
            {"task_id": "t-999", "output": "done", "success": True}
        ]
        with (
            patch(
                "bin.bos_cli.main.bos_call",
                return_value={"status": "success", "data": fake_results},
            ),
            patch("bin.bos_cli.main.console") as mock_console,
            patch("sys.argv", ["bos", "results", "show", "t-999"]),
        ):
            mock_console.print = MagicMock()
            main()  # no SystemExit expected


class TestHandleStatusErrors:
    def test_structured_status_error_prints_message_and_hint(self):
        errors = []
        infos = []
        result = {
            "status": "error",
            "message": "Daemon health check failed",
            "error": {
                "code": "daemon_unreachable",
                "hint": 'Run `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420` in another terminal.',
            },
        }

        with (
            patch("bin.bos_cli.main.make_request", return_value=result),
            patch("bin.bos_cli.main._print_error_payload", side_effect=lambda p, c=None: errors.append(p)),
            patch("bin.bos_cli.main.console"),
        ):
            handle_status(MagicMock())

        assert len(errors) == 1
        assert errors[0] == result


class TestHandleVision:
    def test_daemon_disconnect_exits_with_guidance(self):
        args = MagicMock(objective="Improve throughput")
        errors = []

        with (
            patch("bin.bos_cli.main.bos_call", side_effect=DaemonConnectionError("offline")),
            patch("bin.bos_cli.main._print_error_payload", side_effect=lambda p, c=None: errors.append(p)),
        ):
            with pytest.raises(SystemExit) as exc_info:
                handle_vision(args)

        assert exc_info.value.code == 1
        # Check that error was dispatched to the payload printer
        assert len(errors) == 1
        assert errors[0]["error"]["code"].upper() == "DAEMON_UNREACHABLE"

    def test_unexpected_runtime_error_bubbles(self):
        args = MagicMock(objective="Improve throughput")

        with patch("bin.bos_cli.main.bos_call", side_effect=RuntimeError("boom")):
            with pytest.raises(RuntimeError, match="boom"):
                handle_vision(args)


class TestHandleHealth:
    def test_verbose_health_uses_rpc_probe_for_reachability(self):
        printed = []

        def _print(*args, **kwargs):
            printed.append(" ".join(str(arg) for arg in args))

        with (
            patch("bin.bos_cli.main.make_request", return_value={"status": "success", "data": []}),
            patch("bin.bos_cli.main.console") as mock_console,
            patch("bin.bos_cli.main.print_success"),
        ):
            mock_console.print.side_effect = _print
            handle_health(MagicMock(verbose=True))

        assert any(
            ("Daemon reachable:" in line and "YES" in line)
            or ("Daemon:" in line and "reachable" in line)
            for line in printed
        )
        assert any("Known tasks:" in line and "0" in line for line in printed)


# ===========================================================================
# A4 — --json flag on status / health / task list
# ===========================================================================


class TestJsonFlag:
    """--json outputs machine-readable JSON; no Rich console rendering."""

    def test_status_json_flag_outputs_valid_json(self, capsys):
        """`bos status --json` emits JSON when daemon returns healthy data."""
        from bin.bos_cli.main import handle_status

        daemon_data = {
            "status": "healthy",
            "components": {
                "daemon": {"status": "ACTIVE", "uptime_seconds": 42},
            },
        }
        args = MagicMock(json=True)
        with patch("bin.bos_cli.main.make_request", return_value=daemon_data):
            handle_status(args)

        captured = capsys.readouterr()
        import json
        parsed = json.loads(captured.out)
        assert parsed["status"] == "healthy"
        assert "components" in parsed

    def test_status_json_flag_not_set_renders_table(self, capsys):
        """`bos status` without --json renders Rich output (no raw JSON on stdout)."""
        from bin.bos_cli.main import handle_status

        daemon_data = {"status": "healthy", "components": {}}
        args = MagicMock(json=False)
        with (
            patch("bin.bos_cli.main.make_request", return_value=daemon_data),
            patch("bin.bos_cli.main.console") as mock_console,
            patch("bin.bos_cli.main.print_success"),
            patch("bin.bos_cli.main.print_error"),
            patch("bin.bos_cli.main.print_info"),
        ):
            mock_console.rule = MagicMock()
            mock_console.print = MagicMock()
            handle_status(args)
            mock_console.rule.assert_called()  # rule called at least once (table header)

        captured = capsys.readouterr()
        # With all print functions mocked, stdout should be empty
        assert captured.out.strip() == ""

    def test_health_json_flag_outputs_valid_json(self, capsys):
        """`bos health --json` emits JSON with status/issues/daemon_reachable."""
        from bin.bos_cli.main import handle_health

        args = MagicMock(verbose=False, json=True)
        with (
            patch("bin.bos_cli.main.make_request", return_value={"status": "success", "data": []}),
            patch("bin.bos_cli.main.console"),
            patch("bin.bos_cli.main.print_success"),
        ):
            handle_health(args)

        captured = capsys.readouterr()
        import json
        parsed = json.loads(captured.out)
        assert parsed["status"] == "ok"
        assert isinstance(parsed["issues"], list)
        assert "daemon_reachable" in parsed
        assert "version" in parsed

    def test_health_json_flag_includes_issues_on_error(self, capsys, tmp_path):
        """`bos health --json` with issues sets status=error and lists them."""
        import os

        from bin.bos_cli.main import DaemonConnectionError, handle_health

        args = MagicMock(verbose=False, json=True)
        # Point BOS_ROOT at a path missing nucleus/ and organs/
        with (
            patch.dict(os.environ, {"BOS_ROOT": str(tmp_path)}),
            patch("bin.bos_cli.main.make_request", side_effect=DaemonConnectionError("unreachable")),
            patch("bin.bos_cli.main.console"),
            patch("sys.exit"),
        ):
            handle_health(args)

        captured = capsys.readouterr()
        import json
        parsed = json.loads(captured.out)
        assert parsed["status"] == "error"
        assert len(parsed["issues"]) > 0

    def test_task_list_json_flag_outputs_valid_json(self, capsys):
        """`bos task list --json` emits the tasks array as JSON."""
        from bin.bos_cli.main import handle_task_list

        tasks = [
            {"task_id": "t-001", "status": "COMPLETED", "phase": "done", "progress": 100},
            {"task_id": "t-002", "status": "RUNNING", "phase": "exec", "progress": 50},
        ]
        result = {"status": "success", "data": tasks}
        args = MagicMock(json=True)
        with patch("bin.bos_cli.main.bos_call", return_value=result):
            handle_task_list(args)

        captured = capsys.readouterr()
        import json
        parsed = json.loads(captured.out)
        assert len(parsed) == 2
        assert parsed[0]["task_id"] == "t-001"
        assert parsed[1]["status"] == "RUNNING"
