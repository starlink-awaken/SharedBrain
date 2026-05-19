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
# Test Harness Metrics Fallback Typehints ≡ Test
# 内涵 ≝ {Test, Harness, Metrics, Fallback, Typehints}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarnessMetricsFallbackTypehints)}
# 功能 ⊢ {Test_Harness, Harness_Metrics, Metrics_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import builtins
import types
import typing
from pathlib import Path

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "nucleus/Z-Microkernel/infrastructure/monitoring/harness_metrics.py"
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_harness_metrics_without_prometheus(monkeypatch):
    original_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "prometheus_client":
            raise ImportError("simulated missing prometheus")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    return load_module_from_path(
        "test_harness_metrics_without_prometheus",
        MODULE_PATH,
    )


def test_mock_metric_labels_type_hints_resolve_without_prometheus(monkeypatch) -> None:
    module = _load_harness_metrics_without_prometheus(monkeypatch)

    hints = typing.get_type_hints(
        module._MockMetric.labels,
        globalns=module.__dict__,
        localns=module.__dict__,
    )

    assert hints["return"] is module._MockMetric


def test_null_context_manager_special_methods_have_type_hints_without_prometheus(
    monkeypatch,
) -> None:
    module = _load_harness_metrics_without_prometheus(monkeypatch)

    enter_hints = typing.get_type_hints(
        module._NullContextManager.__enter__,
        globalns=module.__dict__,
        localns=module.__dict__,
    )
    exit_hints = typing.get_type_hints(
        module._NullContextManager.__exit__,
        globalns=module.__dict__,
        localns=module.__dict__,
    )

    assert enter_hints["return"] is module._NullContextManager
    assert exit_hints["return"] is type(None)


def test_latency_context_exit_arguments_have_type_hints_without_prometheus(monkeypatch) -> None:
    module = _load_harness_metrics_without_prometheus(monkeypatch)

    hints = typing.get_type_hints(
        module.LatencyContext.__exit__,
        globalns=module.__dict__,
        localns=module.__dict__,
    )

    assert hints["exc_type"] == type[BaseException] | None
    assert hints["exc_val"] == BaseException | None
    assert hints["exc_tb"] == types.TracebackType | None
