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
# Test Collect Baseline ≡ Test
# 内涵 ≝ {Test, Collect, Baseline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCollectBaseline)}
# 功能 ⊢ {Test_Collect, Collect_Baseline, Baseline_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import sqlite3
from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts/collect_baseline.py"


def _load_module():
    return load_module_from_path("collect_baseline_under_test", MODULE_PATH)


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
