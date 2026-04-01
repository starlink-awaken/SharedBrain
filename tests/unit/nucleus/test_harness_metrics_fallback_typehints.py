# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

import builtins
import importlib.util
import typing
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "nucleus/Z-Microkernel/infrastructure/monitoring/harness_metrics.py"


def _load_harness_metrics_without_prometheus(monkeypatch):
    original_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "prometheus_client":
            raise ImportError("simulated missing prometheus")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    spec = importlib.util.spec_from_file_location(
        "test_harness_metrics_without_prometheus",
        MODULE_PATH,
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_mock_metric_labels_type_hints_resolve_without_prometheus(monkeypatch) -> None:
    module = _load_harness_metrics_without_prometheus(monkeypatch)

    hints = typing.get_type_hints(
        module._MockMetric.labels,
        globalns=module.__dict__,
        localns=module.__dict__,
    )

    assert hints["return"] is module._MockMetric
