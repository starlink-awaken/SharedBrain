# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import importlib.util
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts/collect_baseline.py"


def _load_module():
    module_name = "collect_baseline_under_test"
    spec = importlib.util.spec_from_file_location(module_name, MODULE_PATH)
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_collect_factgraph_count_returns_zero_on_database_error(monkeypatch, capsys) -> None:
    module = _load_module()
    monkeypatch.setattr(module.ProjectPaths, "get_db_path", lambda *_args: "fact_graph.db")
    collector = module.BaselineCollector()
    monkeypatch.setattr(
        module.sqlite3,
        "connect",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(sqlite3.DatabaseError("boom")),
    )

    assert collector.collect_factgraph_count() == 0
    assert "无法获取FactGraph计数" in capsys.readouterr().out


def test_benchmark_insert_returns_fallback_on_os_error(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module.ProjectPaths, "get_db_path", lambda *_args: "fact_graph.db")
    collector = module.BaselineCollector()
    monkeypatch.setattr(
        module.sqlite3,
        "connect",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("disk error")),
    )

    assert collector.benchmark_insert() == 250.0


def test_benchmark_query_returns_fallback_on_os_error(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module.ProjectPaths, "get_db_path", lambda *_args: "fact_graph.db")
    collector = module.BaselineCollector()
    monkeypatch.setattr(
        module.sqlite3,
        "connect",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("disk error")),
    )

    assert collector.benchmark_query() == 120.0


def test_assess_quality_returns_default_on_os_error(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module.ProjectPaths, "get_db_path", lambda *_args: "memory.db")
    collector = module.BaselineCollector()
    monkeypatch.setattr(
        module.sqlite3,
        "connect",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("disk error")),
    )

    assert collector.assess_quality() == 0.72


def test_calculate_daily_eu_returns_default_on_os_error(monkeypatch) -> None:
    module = _load_module()
    monkeypatch.setattr(module.ProjectPaths, "get_db_path", lambda *_args: "memory.db")
    collector = module.BaselineCollector()
    monkeypatch.setattr(
        module.sqlite3,
        "connect",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("disk error")),
    )

    assert collector.calculate_daily_eu() == 450.0
