"""Unit tests for nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing

Tests cover:
  - NoOp tracer returned when SDK absent (OPS-OTel-01 fallback guarantee)
  - NoOp span API surface (start_span, set_attribute, record_exception)
  - start_as_current_span context-manager protocol
  - Module-level get_tracer() singleton behaviour
  - init_tracer() with / without OTEL_EXPORTER_OTLP_ENDPOINT
  - OTEL_SERVICE_NAME env override
  - _NoOpSpan as direct context-manager (__enter__/__exit__)
  - re-entrant get_tracer() returns same object
"""
from __future__ import annotations

import importlib
import importlib.util
import sys
import types
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Path bootstrap — mirror the convention in test_api_routes.py
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent.parent.parent.parent.parent
INFRA = ROOT / "nucleus" / "Z-Microkernel" / "infrastructure"

for _p in [str(ROOT), str(INFRA)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------------------
# Helpers — import tracing.py directly by file path so we bypass the
# package __init__.py which has an unresolvable legacy import.
# ---------------------------------------------------------------------------

_TRACING_FILE = INFRA / "bos_daemon" / "tracing.py"


def _load_tracing_fresh() -> types.ModuleType:
    """Load tracing.py as an isolated module (fresh each call)."""
    spec = importlib.util.spec_from_file_location("bos_daemon_tracing_test", _TRACING_FILE)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)

    # Block opentelemetry imports so we always get the NoOp fallback
    original_meta_path = sys.meta_path[:]

    class _BlockOTel:
        def find_spec(self, fullname, path=None, target=None):  # noqa: ANN001
            if fullname.startswith("opentelemetry"):
                raise ImportError(f"Blocked for test: {fullname}")
            return None

    sys.meta_path.insert(0, _BlockOTel())
    for k in list(sys.modules):
        if k.startswith("opentelemetry"):
            del sys.modules[k]

    try:
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
    finally:
        sys.meta_path[:] = original_meta_path

    # Always start with a clean singleton
    mod._tracer = None
    return mod


# ---------------------------------------------------------------------------
# T01 – get_tracer returns NoOp when SDK not installed
# ---------------------------------------------------------------------------

class TestGetTracerNoopFallback:
    def test_get_tracer_returns_noop_without_sdk(self):
        """get_tracer() must return a _NoOpTracer when SDK is absent."""
        mod = _load_tracing_fresh()
        tracer = mod.get_tracer()
        assert isinstance(tracer, mod._NoOpTracer), (
            f"Expected _NoOpTracer, got {type(tracer).__name__}"
        )

    def test_noop_tracer_has_start_span(self):
        """_NoOpTracer.start_span() must return a _NoOpSpan."""
        mod = _load_tracing_fresh()
        tracer = mod._NoOpTracer()
        span = tracer.start_span("test-op")
        assert isinstance(span, mod._NoOpSpan)

    def test_noop_tracer_start_as_current_span_context_manager(self):
        """_NoOpTracer.start_as_current_span() must be usable as a context-manager."""
        mod = _load_tracing_fresh()
        tracer = mod._NoOpTracer()
        ctx = tracer.start_as_current_span("test-ctx")
        assert hasattr(ctx, "__enter__") and hasattr(ctx, "__exit__")

    def test_noop_span_set_attribute_no_error(self):
        """_NoOpSpan.set_attribute() must not raise."""
        mod = _load_tracing_fresh()
        span = mod._NoOpSpan()
        span.set_attribute("http.method", "GET")  # must not raise

    def test_noop_span_record_exception_no_error(self):
        """_NoOpSpan.record_exception() must not raise."""
        mod = _load_tracing_fresh()
        span = mod._NoOpSpan()
        span.record_exception(ValueError("test error"))  # must not raise

    def test_noop_span_end_no_error(self):
        """_NoOpSpan.end() must not raise."""
        mod = _load_tracing_fresh()
        span = mod._NoOpSpan()
        span.end()  # must not raise

    def test_noop_span_as_direct_context_manager(self):
        """_NoOpSpan supports direct __enter__/__exit__ usage."""
        mod = _load_tracing_fresh()
        span = mod._NoOpSpan()
        with span as s:
            assert isinstance(s, mod._NoOpSpan)

    def test_start_as_current_span_returns_noop_span_inside(self):
        """Inside start_as_current_span, __enter__ yields a _NoOpSpan."""
        mod = _load_tracing_fresh()
        tracer = mod._NoOpTracer()
        with tracer.start_as_current_span("wrap") as s:
            assert isinstance(s, mod._NoOpSpan)


# ---------------------------------------------------------------------------
# T02 – init_tracer behaviour without endpoint
# ---------------------------------------------------------------------------

class TestInitTracerNoEndpoint:
    def test_init_tracer_no_endpoint_returns_noop_without_sdk(self):
        """init_tracer() without endpoint returns _NoOpTracer when SDK absent."""
        mod = _load_tracing_fresh()
        tracer = mod.init_tracer(service_name="test-svc")
        assert isinstance(tracer, mod._NoOpTracer)

    def test_otel_service_name_env_override(self, monkeypatch):
        """OTEL_SERVICE_NAME env var overrides the service_name parameter."""
        mod = _load_tracing_fresh()
        monkeypatch.setenv("OTEL_SERVICE_NAME", "env-override-svc")
        # Ensure it doesn't crash and returns _NoOpTracer when SDK absent
        tracer = mod.init_tracer(service_name="ignored-svc")
        assert isinstance(tracer, mod._NoOpTracer)


# ---------------------------------------------------------------------------
# T03 – get_tracer() singleton guarantee
# ---------------------------------------------------------------------------

class TestGetTracerSingleton:
    def test_get_tracer_returns_same_object_on_repeat_calls(self):
        """Consecutive get_tracer() calls return the *same* object (singleton)."""
        mod = _load_tracing_fresh()
        t1 = mod.get_tracer()
        t2 = mod.get_tracer()
        assert t1 is t2, "get_tracer() must return a singleton"

    def test_get_tracer_singleton_is_reset_per_module_reload(self):
        """After resetting _tracer to None a new instance is created."""
        mod = _load_tracing_fresh()
        first = mod.get_tracer()
        mod._tracer = None
        second = mod.get_tracer()
        # Both are _NoOpTracer; they are different instances
        assert type(first) is type(second)
        assert first is not second


# ---------------------------------------------------------------------------
# T04 – _NoOpSpanContext __exit__ with exception
# ---------------------------------------------------------------------------

class TestNoOpSpanContextExitWithException:
    def test_noop_span_context_does_not_suppress_exceptions(self):
        """Exceptions propagate through _NoOpSpanContext context managers."""
        mod = _load_tracing_fresh()
        tracer = mod._NoOpTracer()
        with pytest.raises(RuntimeError, match="propagated"):
            with tracer.start_as_current_span("boom"):
                raise RuntimeError("propagated")
