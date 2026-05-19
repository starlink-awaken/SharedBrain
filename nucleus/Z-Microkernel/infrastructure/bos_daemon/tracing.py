from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tracing ≡ Module
# 内涵 ≝ {Tracing}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Tracing)}
# 功能 ⊢ {Init_Tracing, Execute_Tracing, Validate_Tracing}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---

"""OpenTelemetry initialisation for SharedBrain B-OS.

Design principle (OPS-OTel-01):
  - **Zero hard dependency**: opentelemetry-sdk is an *optional* extra.
    If it is not installed the module silently falls back to a NoOp
    implementation so the daemon starts without tracing rather than crashing.
  - **Single init point**: call ``init_tracer()`` once at process start;
    afterwards use ``get_tracer()`` anywhere in the codebase.
  - **OTLP-first**: when ``OTEL_EXPORTER_OTLP_ENDPOINT`` is set the SDK ships
    spans via gRPC.  Without an endpoint the SDK falls back to a
    ConsoleSpanExporter (useful during local development).
"""

import logging
import os

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def init_tracer(service_name: str = "sharedbrain-bos") -> object:
    """Initialise OpenTelemetry tracer.

    Returns a real ``opentelemetry.trace.Tracer`` when the SDK is installed,
    otherwise returns a :class:`_NoOpTracer` that is API-compatible but
    discards all spans.

    Parameters
    ----------
    service_name:
        OTel ``service.name`` resource attribute.  Defaults to
        ``"sharedbrain-bos"``; override via the ``OTEL_SERVICE_NAME``
        environment variable or by passing explicitly.

    Environment variables honoured
    ------------------------------
    OTEL_EXPORTER_OTLP_ENDPOINT
        gRPC endpoint for the OTLP exporter, e.g.
        ``http://otel-collector:4317``.  When empty the SDK uses a
        ``ConsoleSpanExporter`` instead (handy for local dev / CI).
    OTEL_SERVICE_NAME
        Overrides the ``service_name`` parameter if set.
    """
    # Env var wins over parameter
    service_name = os.environ.get("OTEL_SERVICE_NAME", service_name)

    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import SERVICE_NAME, Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        otlp_endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "")

        resource = Resource(attributes={SERVICE_NAME: service_name})
        provider = TracerProvider(resource=resource)

        if otlp_endpoint:
            try:
                from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
                    OTLPSpanExporter,
                )

                exporter = OTLPSpanExporter(endpoint=otlp_endpoint)
                provider.add_span_processor(BatchSpanProcessor(exporter))
                _log.info("OpenTelemetry OTLP exporter configured: %s", otlp_endpoint)
            except ImportError:
                _log.debug("OTLP exporter not available, falling back to ConsoleSpanExporter")
                from opentelemetry.sdk.trace.export import (
                    ConsoleSpanExporter,
                    SimpleSpanProcessor,
                )

                provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
        else:
            # No endpoint configured — use console exporter for visibility
            from opentelemetry.sdk.trace.export import (
                ConsoleSpanExporter,
                SimpleSpanProcessor,
            )

            provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

        trace.set_tracer_provider(provider)
        _log.info("OpenTelemetry tracer initialised for service: %s", service_name)
        return trace.get_tracer(service_name)

    except ImportError:
        _log.debug("opentelemetry-sdk not installed — using NoOp tracer (no spans emitted)")
        return _NoOpTracer()


def get_tracer() -> object:
    """Return (and lazily initialise) the module-level default tracer.

    Suitable for import-time use::

        from nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing import get_tracer
        tracer = get_tracer()

        with tracer.start_as_current_span("my-operation"):
            ...
    """
    global _tracer
    if _tracer is None:
        _tracer = init_tracer()
    return _tracer


# ---------------------------------------------------------------------------
# NoOp fallback implementation
# ---------------------------------------------------------------------------


class _NoOpTracer:
    """API-compatible tracer used when the OTel SDK is not installed.

    All methods are no-ops; no spans are created, recorded, or exported.
    This ensures the rest of the codebase can use the tracer API
    unconditionally without guarding every call with ``if sdk_available``.
    """

    def start_span(self, name: str, **kwargs: object) -> _NoOpSpan:
        return _NoOpSpan()

    def start_as_current_span(self, name: str, **kwargs: object) -> _NoOpSpanContext:
        return _NoOpSpanContext()


class _NoOpSpan:
    """No-operation span returned by :class:`_NoOpTracer`."""

    def end(self) -> None:
        pass

    def set_attribute(self, key: str, value: object) -> None:
        pass

    def record_exception(self, exc: BaseException) -> None:
        pass

    def __enter__(self) -> _NoOpSpan:
        return self

    def __exit__(self, *args: object) -> None:
        pass


class _NoOpSpanContext:
    """Context manager returned by :meth:`_NoOpTracer.start_as_current_span`."""

    def __enter__(self) -> _NoOpSpan:
        return _NoOpSpan()

    def __exit__(self, *args: object) -> None:
        pass


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_tracer: object | None = None
