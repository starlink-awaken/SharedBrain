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
# Test Bos Cli Results Fallback ≡ Test
# 内涵 ≝ {Test, Bos, Cli, Results, Fallback}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCliResultsFallback)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import importlib
import sys
import types
from types import SimpleNamespace

import pytest

from bin.bos_cli.api_client import DaemonConnectionError

cli_main = importlib.import_module("bin.bos_cli.main")


class _FakeTable:
    def __init__(self) -> None:
        self.rows: list[tuple[str, ...]] = []

    def add_row(self, *cells: str) -> None:
        self.rows.append(cells)


def _install_result_bus(monkeypatch: pytest.MonkeyPatch, results: list[dict]) -> None:
    result_bus_module = types.ModuleType("result_bus")

    class ResultBus:
        def list_results(self) -> list[dict]:
            return results

    result_bus_module.ResultBus = ResultBus
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.engine.result_bus",
        result_bus_module,
    )


def _raise_daemon_error(*_args, **_kwargs):
    raise DaemonConnectionError("daemon offline")


def test_handle_results_list_falls_back_to_result_bus(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed: list[object] = []
    tables: list[_FakeTable] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-1",
                "worker_id": "worker-a",
                "status": "success",
                "quality_score": 0.91,
                "timestamp": "now",
            }
        ],
    )
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)

    cli_main.handle_results_list(SimpleNamespace())

    assert tables
    assert tables[0].rows[0][0] == "task-1"
    assert printed == [tables[0]]


def test_handle_results_list_empty_state_points_back_to_task_submit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    infos: list[str] = []
    _install_result_bus(monkeypatch, [])
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main, "print_info", infos.append)

    cli_main.handle_results_list(SimpleNamespace())

    assert infos == [
        "No results yet.",
        "Next: run bos task submit --intent '...' --yes, then check bos task status <task_id>.",
    ]


def test_handle_results_show_falls_back_to_result_bus(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed: list[object] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-2",
                "worker_id": "worker-b",
                "status": "success",
                "output": "hello",
                "quality_score": 0.77,
            }
        ],
    )
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    aggregator_module = types.ModuleType("result_aggregator")

    class ResultAggregator:
        def aggregate(self, task_results, task_id: str):
            assert task_id == "task-2"
            assert len(task_results) == 1
            assert task_results[0].task_id == "task-2"
            return SimpleNamespace(
                combined_output="hello",
                markdown_report="# report",
            )

        def to_rich_panel(self, report):
            return {"panel": report.markdown_report}

    aggregator_module.ResultAggregator = ResultAggregator
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.result_aggregator",
        aggregator_module,
    )

    cli_main.handle_results_show(SimpleNamespace(task_id="task-2", verbose=False))

    assert {"panel": "# report"} in printed
    assert "hello" in printed


def test_handle_results_show_missing_task_points_to_results_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    infos: list[str] = []
    _install_result_bus(monkeypatch, [])
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main, "print_info", infos.append)
    monkeypatch.setattr(cli_main, "print_error", lambda *_args, **_kwargs: None)

    cli_main.handle_results_show(SimpleNamespace(task_id="task-missing", verbose=False))

    assert infos == [
        "Use 'bos results list' to see available results.",
        "If the task is still running, re-check it with 'bos task status task-missing'.",
    ]


def test_handle_results_show_prints_orchestration_audit_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed: list[object] = []
    tables: list[_FakeTable] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-3",
                "worker_id": "worker-c",
                "status": "success",
                "output": "payload",
                "quality_score": 0.88,
            }
        ],
    )
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)

    aggregator_module = types.ModuleType("result_aggregator")

    class ResultAggregator:
        def aggregate(self, task_results, task_id: str):
            assert task_id == "task-3"
            assert len(task_results) == 1
            return SimpleNamespace(
                combined_output="payload",
                markdown_report="# report",
                orchestration_metadata={
                    "worker-c": {
                        "orchestration_id": "orch-321",
                        "orchestration_target": "agent_cli:writer",
                        "control_plane": "cockpit",
                    }
                },
            )

        def to_rich_panel(self, report):
            return {"panel": report.markdown_report}

    aggregator_module.ResultAggregator = ResultAggregator
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.result_aggregator",
        aggregator_module,
    )

    cli_main.handle_results_show(SimpleNamespace(task_id="task-3", verbose=False))

    assert {"panel": "# report"} in printed
    assert "payload" in printed
    assert len(tables) == 1
    assert tables[0].rows == [("worker-c", "orch-321", "agent_cli:writer", "cockpit")]
    assert tables[0] in printed


def test_handle_results_show_projects_orchestration_metadata_from_raw_results(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed: list[object] = []
    tables: list[_FakeTable] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-4",
                "worker_id": "worker-d",
                "status": "success",
                "output": "payload-2",
                "quality_score": 0.92,
                "orchestration_id": "orch-654",
                "orchestration_target": "agent_cli:review",
                "control_plane": "cockpit",
            }
        ],
    )
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)

    aggregator_module = types.ModuleType("result_aggregator")

    class ResultAggregator:
        def aggregate(self, task_results, task_id: str):
            assert task_id == "task-4"
            assert len(task_results) == 1
            assert task_results[0].orchestration_id == "orch-654"
            return SimpleNamespace(
                combined_output="payload-2",
                markdown_report="# report",
                orchestration_metadata={},
            )

        def to_rich_panel(self, report):
            return {"panel": report.markdown_report}

        def to_markdown(self, report):
            return f"# report\nmetadata={bool(report.orchestration_metadata)}"

    aggregator_module.ResultAggregator = ResultAggregator
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.result_aggregator",
        aggregator_module,
    )

    cli_main.handle_results_show(SimpleNamespace(task_id="task-4", verbose=False))

    assert {"panel": "# report\nmetadata=True"} in printed
    assert "payload-2" in printed
    assert len(tables) == 1
    assert tables[0].rows == [("worker-d", "orch-654", "agent_cli:review", "cockpit")]


def test_handle_results_show_renders_result_home_journey_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    printed: list[object] = []
    tables: list[_FakeTable] = []
    _install_result_bus(
        monkeypatch,
        [
            {
                "task_id": "task-5",
                "worker_id": "worker-e",
                "status": "success",
                "output": "flagship payload",
                "quality_score": 0.93,
                "journey_id": "flagship_research",
                "journey_display_name": "Flagship research result-home journey",
            }
        ],
    )
    monkeypatch.setattr(cli_main, "bos_call", _raise_daemon_error)
    monkeypatch.setattr(cli_main.console, "print", lambda obj: printed.append(obj))

    def _fake_create_table(*_args, **_kwargs) -> _FakeTable:
        table = _FakeTable()
        tables.append(table)
        return table

    monkeypatch.setattr(cli_main, "create_table", _fake_create_table)

    aggregator_module = types.ModuleType("result_aggregator")

    class ResultAggregator:
        def aggregate(self, task_results, task_id: str):
            assert task_id == "task-5"
            assert len(task_results) == 1
            assert task_results[0].journey_id == "flagship_research"
            return SimpleNamespace(
                combined_output="flagship payload",
                markdown_report="# report",
                orchestration_metadata={},
            )

        def to_rich_panel(self, report):
            return {"panel": report.markdown_report}

    aggregator_module.ResultAggregator = ResultAggregator
    monkeypatch.setitem(
        sys.modules,
        "organs.D_Execution.organs.result_aggregator",
        aggregator_module,
    )

    cli_main.handle_results_show(SimpleNamespace(task_id="task-5", verbose=False))

    assert {"panel": "# report"} in printed
    assert "flagship payload" in printed
    assert len(tables) == 1
    assert tables[0].rows == [
        (
            "flagship_research",
            "Flagship research result-home journey",
            "Review evidence, lineage, and suggested next actions.",
        )
    ]
