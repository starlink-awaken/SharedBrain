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
# Test Prometheus Bridge Exception Governance ≡ Test
# 内涵 ≝ {Test, Prometheus, Bridge, Exception, Governance}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestPrometheusBridgeExceptionGovernance)}
# 功能 ⊢ {Test_Prometheus, Prometheus_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

from unittest.mock import patch

import pytest

from organs.D_Monitoring.organs.prometheus_bridge import PrometheusBridge


class ExternalCollectorLoadError(RuntimeError):
    """Runtime error raised by an external collector import dependency."""


class ExternalCollectorMutationError(TypeError):
    """Type error raised by an external daemon collector."""


def test_get_daemon_collector_propagates_external_runtime_error() -> None:
    bridge = PrometheusBridge(namespace="bos")

    with (
        patch(
            "importlib.import_module",
            side_effect=ExternalCollectorLoadError("collector boom"),
        ),
        pytest.raises(ExternalCollectorLoadError, match="collector boom"),
    ):
        bridge._get_daemon_collector()


def test_get_daemon_collector_wraps_supported_import_error() -> None:
    bridge = PrometheusBridge(namespace="bos")

    with patch("importlib.import_module", side_effect=ImportError("missing collector")):
        collector = bridge._get_daemon_collector()

    assert collector is None


def test_set_gauge_propagates_external_type_error() -> None:
    bridge = PrometheusBridge(namespace="bos")
    bridge.register_gauge("latency_ms", "Latency")

    class _Collector:
        def set(self, *_args, **_kwargs) -> None:
            raise ExternalCollectorMutationError("set boom")

    bridge._daemon_collector = _Collector()

    with pytest.raises(ExternalCollectorMutationError, match="set boom"):
        bridge.set_gauge("latency_ms", 12.5)


def test_set_gauge_wraps_supported_type_error() -> None:
    bridge = PrometheusBridge(namespace="bos")
    bridge.register_gauge("latency_ms", "Latency")

    class _Collector:
        def set(self, *_args, **_kwargs) -> None:
            raise TypeError("supported set boom")

    bridge._daemon_collector = _Collector()
    bridge.set_gauge("latency_ms", 12.5)

    assert "12.5" in bridge.expose_metrics()


def test_increment_counter_propagates_external_type_error() -> None:
    bridge = PrometheusBridge(namespace="bos")
    bridge.register_counter("requests_total", "Requests")

    class _Collector:
        def inc(self, *_args, **_kwargs) -> None:
            raise ExternalCollectorMutationError("inc boom")

    bridge._daemon_collector = _Collector()

    with pytest.raises(ExternalCollectorMutationError, match="inc boom"):
        bridge.increment_counter("requests_total", amount=1.0)


def test_increment_counter_wraps_supported_attribute_error() -> None:
    bridge = PrometheusBridge(namespace="bos")
    bridge.register_counter("requests_total", "Requests")

    class _Collector:
        def inc(self, *_args, **_kwargs) -> None:
            raise AttributeError("supported inc boom")

    bridge._daemon_collector = _Collector()
    bridge.increment_counter("requests_total", amount=2.0)

    assert "2.0" in bridge.expose_metrics()
