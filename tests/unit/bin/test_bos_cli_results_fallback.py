# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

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
