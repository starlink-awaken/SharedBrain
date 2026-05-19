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
# Test Cognitive Cell Concurrent Exception Governance ≡ Test
# 内涵 ≝ {Test, Cognitive, Cell, Concurrent, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCognitiveCellConcurrentExceptionGovernance)}
# 功能 ⊢ {Test_Cognitive, Cognitive_Cell, Cell_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = PROJECT_ROOT / "tests/stress/test_cognitive_cell_concurrent.py"
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_cognitive_stress_module():
    return load_module_from_path("wave45_cognitive_stress", MODULE_PATH)


class ExternalCognitiveStressError(RuntimeError):
    """RuntimeError raised by an external dependency during cognitive stress tests."""


def _make_coordinator(
    module,
    *,
    query_error_factory=None,
    cache_error_factory=None,
):
    coordinator = SimpleNamespace(
        _l1_cache={},
        _l2_cache={},
        _version_map={},
        _lock=threading.RLock(),
    )

    def query(query_str: str):
        with coordinator._lock:
            if query_error_factory is not None:
                error = query_error_factory(query_str)
                if error is not None:
                    raise error

            if query_str in coordinator._l1_cache:
                coordinator._l1_cache[query_str]["hits"] += 1
                return coordinator._l1_cache[query_str]["result"]

            result = module.QueryResult(
                found=True,
                data=f"Answer for {query_str}",
                level=module.CacheLevel.L1_QUERY,
                latency_ms=0.5,
                metadata={"cache_level": "L1_QUERY"},
            )
            coordinator._l1_cache[query_str] = {
                "result": result,
                "hits": 1,
                "version": module.CacheVersion(),
            }
            return result

    def cache_lesson(lesson) -> bool:
        with coordinator._lock:
            if cache_error_factory is not None:
                error = cache_error_factory(lesson)
                if error is not None:
                    raise error

            key = f"lesson:{lesson.lesson_id}"
            coordinator._l2_cache[key] = {
                "lesson": lesson,
                "version": module.CacheVersion(),
            }
            return True

    coordinator.query = query
    coordinator.cache_lesson = cache_lesson
    return coordinator


def _make_stress_metrics() -> dict[str, object]:
    return {
        "total_operations": 0,
        "successful_operations": 0,
        "failed_operations": 0,
        "deadlocks_detected": 0,
        "latencies_ms": [],
        "p50_latency": 0.0,
        "p95_latency": 0.0,
        "p99_latency": 0.0,
        "max_latency": 0.0,
        "min_latency": float("inf"),
        "throughput_ops_per_sec": 0.0,
    }


def test_concurrent_queries_propagates_external_query_error() -> None:
    module = _load_cognitive_stress_module()
    raised = False
    gate = threading.Lock()

    def query_error_factory(_query: str):
        nonlocal raised
        with gate:
            if not raised:
                raised = True
                return ExternalCognitiveStressError("external query failed")
        return None

    coordinator = _make_coordinator(module, query_error_factory=query_error_factory)

    with pytest.raises(ExternalCognitiveStressError, match="external query failed"):
        module.TestConcurrentQueries().test_concurrent_queries_100_workers(
            coordinator,
            _make_stress_metrics(),
        )


def test_concurrent_cache_updates_records_supported_runtime_error() -> None:
    module = _load_cognitive_stress_module()
    raised = False
    gate = threading.Lock()

    def cache_error_factory(_lesson):
        nonlocal raised
        with gate:
            if not raised:
                raised = True
                return RuntimeError("supported cache failure")
        return None

    coordinator = _make_coordinator(module, cache_error_factory=cache_error_factory)

    with pytest.raises(AssertionError, match="Cache update errors"):
        module.TestConcurrentCacheUpdates().test_concurrent_cache_updates(
            coordinator,
            _make_stress_metrics(),
        )


def test_concurrent_cache_updates_propagates_external_cache_error() -> None:
    module = _load_cognitive_stress_module()
    raised = False
    gate = threading.Lock()

    def cache_error_factory(_lesson):
        nonlocal raised
        with gate:
            if not raised:
                raised = True
                return ExternalCognitiveStressError("external cache failed")
        return None

    coordinator = _make_coordinator(module, cache_error_factory=cache_error_factory)

    with pytest.raises(ExternalCognitiveStressError, match="external cache failed"):
        module.TestConcurrentCacheUpdates().test_concurrent_cache_updates(
            coordinator,
            _make_stress_metrics(),
        )


def test_sustained_load_performance_propagates_external_query_error() -> None:
    module = _load_cognitive_stress_module()

    def query_error_factory(_query: str):
        return ExternalCognitiveStressError("sustained load failed")

    coordinator = _make_coordinator(module, query_error_factory=query_error_factory)

    with pytest.raises(ExternalCognitiveStressError, match="sustained load failed"):
        module.TestPerformanceDegradation().test_sustained_load_performance(coordinator)


def test_mixed_workload_propagates_external_query_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_cognitive_stress_module()
    raised = False
    gate = threading.Lock()

    def query_error_factory(_query: str):
        nonlocal raised
        with gate:
            if not raised:
                raised = True
                return ExternalCognitiveStressError("mixed workload failed")
        return None

    coordinator = _make_coordinator(module, query_error_factory=query_error_factory)

    import random

    monkeypatch.setattr(random, "random", lambda: 0.0)

    with pytest.raises(ExternalCognitiveStressError, match="mixed workload failed"):
        module.TestMixedConcurrentOperations().test_mixed_workload_stress(
            coordinator,
            _make_stress_metrics(),
        )
