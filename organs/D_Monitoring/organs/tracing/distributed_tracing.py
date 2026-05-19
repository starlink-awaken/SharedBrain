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
# Distributed Tracing ≡ Module
# 内涵 ≝ {Distributed, Tracing}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DistributedTracing)}
# 功能 ⊢ {Distributed_Tracing, Init_Distributed, Validate_Tracing}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-17
Authority: 5
Keywords: [monitoring, tracing, opentelemetry, distributed, observability]
---

Distributed tracing integration with OpenTelemetry.

Provides OpenTelemetry integration for B-OS distributed tracing:
- OpenTelemetry SDK initialization and configuration
- Span context propagation across B-OS components
- Trace ID correlation with existing TraceContext
- Export to standard OTLP backends (Jaeger, Tempo, etc.)
- Automatic instrumentation hooks for BOS-URI calls
"""


import logging
from contextvars import ContextVar
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nucleus.Z_Spore.interfaces.trace_context import TraceContext, get_current_trace

if TYPE_CHECKING:
    from collections.abc import Callable

logger = logging.getLogger(__name__)

# Context variable for storing the current OTel span
_current_otel_span: ContextVar[OTelSpanContext | None] = ContextVar(
    "_current_otel_span", default=None
)

# OpenTelemetry is optional — gracefully degrade if not installed
_OPENTELEMETRY_AVAILABLE = False
try:
    from opentelemetry import trace
    from opentelemetry.context import Context
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
    from opentelemetry.trace import Status, StatusCode
    from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

    _OPENTELEMETRY_AVAILABLE = True
except ImportError:
    logger.debug("OpenTelemetry not available — distributed tracing features disabled")


@dataclass
class OTelSpanContext:
    """Wrapper for OpenTelemetry span context.

    Stores the OpenTelemetry span and carrier for context propagation.
    """

    span: trace.Span | None
    carrier: dict[str, str]
    context: Context | None

    def to_header(self) -> str:
        """Serialize to trace parent header format."""
        if not _OPENTELEMETRY_AVAILABLE:
            return ""
        propagator = TraceContextTextMapPropagator()
        headers: dict[str, str] = {}
        propagator.inject(headers, context=self.context)
        return headers.get("traceparent", "")


@dataclass
class TracingConfig:
    """Configuration for distributed tracing.

    Attributes:
        service_name: Name of the service (default: "b-os")
        service_version: Service version string
        exporter_type: Exporter type ("console", "otlp", "jaeger", "tempo")
        exporter_endpoint: OTLP endpoint URL (for otlp/jaeger/tempo)
        sample_rate: Sampling rate (0.0 to 1.0)
        batch_timeout: Batch export timeout in seconds
        max_queue_size: Maximum queue size for span export
        max_export_batch_size: Maximum batch size for export
    """

    service_name: str = "b-os"
    service_version: str = "1.0.0"
    exporter_type: str = "console"
    exporter_endpoint: str = "http://localhost:4317"
    sample_rate: float = 1.0
    batch_timeout: int = 30
    max_queue_size: int = 2048
    max_export_batch_size: int = 512


class DistributedTracing:
    """OpenTelemetry-based distributed tracing integration.

    Provides seamless integration between B-OS TraceContext and OpenTelemetry,
    enabling export to standard observability backends.

    Example:
        >>> tracer = DistributedTracing()
        >>> with tracer.start_span("bos://D-Memory/store"):
        ...     # Your code here
        ...     pass
    """

    def __init__(self, config: TracingConfig | None = None) -> None:
        """Initialize the distributed tracing integrator.

        Args:
            config: Tracing configuration. If None, uses defaults.
        """
        self._config = config or TracingConfig()
        self._initialized = False
        self._tracer_provider: trace.TracerProvider | None = None
        self._tracer: trace.Tracer | None = None
        self._propagator: TraceContextTextMapPropagator | None = None

        if _OPENTELEMETRY_AVAILABLE:
            self._initialize_otel()

    def _initialize_otel(self) -> None:
        """Initialize OpenTelemetry SDK with configured exporters."""
        if self._initialized:
            return

        # Create resource with service metadata
        resource = Resource.create(
            {
                "service.name": self._config.service_name,
                "service.version": self._config.service_version,
            }
        )

        # Configure tracer provider
        self._tracer_provider = TracerProvider(resource=resource)

        # Configure exporter based on type
        exporter = self._create_exporter()
        if exporter:
            processor = BatchSpanProcessor(
                exporter,
                max_queue_size=self._config.max_queue_size,
                max_export_batch_size=self._config.max_export_batch_size,
                export_timeout_millis=self._config.batch_timeout * 1000,
            )
            self._tracer_provider.add_span_processor(processor)

        # Set global tracer provider
        trace.set_tracer_provider(self._tracer_provider)  # type: ignore[arg-type]

        # Get tracer
        self._tracer = self._tracer_provider.get_tracer(
            __name__,
            schema_url="https://opentelemetry.io/schemas/1.11.0",
        )

        # Initialize propagator
        self._propagator = TraceContextTextMapPropagator()

        self._initialized = True
        logger.info(
            "OpenTelemetry initialized: exporter=%s, service=%s",
            self._config.exporter_type,
            self._config.service_name,
        )

    def _create_exporter(self) -> trace.SpanExporter | None:
        """Create span exporter based on configuration."""
        if not _OPENTELEMETRY_AVAILABLE:
            return None

        exporter_type = self._config.exporter_type.lower()

        if exporter_type == "console":
            return ConsoleSpanExporter()

        elif exporter_type == "otlp":
            try:
                from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
                    OTLPSpanExporter,
                )

                return OTLPSpanExporter(endpoint=self._config.exporter_endpoint, insecure=True)
            except ImportError:
                logger.warning("OTLP exporter not available — falling back to console")
                return ConsoleSpanExporter()

        elif exporter_type == "jaeger":
            try:
                from opentelemetry.exporter.jaeger.thrift import JaegerExporter

                return JaegerExporter(
                    agent_host_name=self._config.exporter_endpoint.split(":")[1].strip("/"),
                    agent_port=6831,
                )
            except ImportError:
                logger.warning("Jaeger exporter not available — falling back to console")
                return ConsoleSpanExporter()

        else:
            logger.warning("Unknown exporter type '%s' — using console", exporter_type)
            return ConsoleSpanExporter()

    def start_span(
        self,
        name: str,
        parent_trace: TraceContext | None = None,
        **attributes: str,
    ) -> OTelSpanContext:
        """Start a new OpenTelemetry span.

        Args:
            name: Span name (typically a BOS-URI or operation name)
            parent_trace: Optional parent TraceContext for correlation
            **attributes: Additional span attributes

        Returns:
            OTelSpanContext containing the span and propagation carrier
        """
        if not _OPENTELEMETRY_AVAILABLE or self._tracer is None:
            return OTelSpanContext(span=None, carrier={}, context=None)

        # Build span attributes
        span_attrs = {
            "bos.span.name": name,
            "bos.span.kind": "internal",
        }
        span_attrs.update(attributes)

        # Link with parent trace if provided
        parent_context = None
        if parent_trace:
            # Extract trace ID from parent
            span_attrs["bos.trace_id"] = parent_trace.trace_id
            span_attrs["bos.root_span"] = parent_trace.root_span

        # Start the span
        span = self._tracer.start_as_current_span(
            name,
            attributes=span_attrs,
            context=parent_context,
        )

        # Create carrier for propagation
        carrier: dict[str, str] = {}
        if self._propagator:
            self._propagator.inject(carrier)

        span_context = OTelSpanContext(
            span=span.__enter__() if hasattr(span, "__enter__") else span,
            carrier=carrier,
            context=trace.get_current(),
        )

        # Store in context
        _current_otel_span.set(span_context)

        return span_context

    def end_span(self, span_context: OTelSpanContext, success: bool = True) -> None:
        """End an OpenTelemetry span.

        Args:
            span_context: The span context to end
            success: Whether the operation succeeded
        """
        if not _OPENTELEMETRY_AVAILABLE or span_context.span is None:
            return

        # Set span status
        if success:
            span_context.span.set_status(Status(StatusCode.OK))
        else:
            span_context.span.set_status(Status(StatusCode.ERROR, "Operation failed"))

        # End the span
        if hasattr(span_context.span, "__exit__"):
            span_context.span.__exit__(None, None, None)
        else:
            span_context.span.end()

        # Clear from context
        _current_otel_span.set(None)

    def inject_trace_context(
        self,
        headers: dict[str, str],
        trace_context: TraceContext | None = None,
    ) -> dict[str, str]:
        """Inject trace context into HTTP headers.

        Args:
            headers: Existing headers dictionary
            trace_context: Optional TraceContext to inject

        Returns:
            Updated headers with trace context
        """
        if not _OPENTELEMETRY_AVAILABLE or self._propagator is None:
            return headers

        # Use current trace if not provided
        if trace_context is None:
            trace_context = get_current_trace()

        # Inject OpenTelemetry trace context
        carrier = dict(headers)
        self._propagator.inject(carrier)

        # Add B-OS trace ID for correlation
        if trace_context:
            carrier["X-BOS-Trace-ID"] = trace_context.trace_id
            carrier["X-BOS-Root-Span"] = trace_context.root_span

        return carrier

    def extract_trace_context(
        self, headers: dict[str, str]
    ) -> tuple[Context | None, TraceContext | None]:
        """Extract trace context from HTTP headers.

        Args:
            headers: Incoming HTTP headers

        Returns:
            Tuple of (OpenTelemetry Context, B-OS TraceContext)
        """
        if not _OPENTELEMETRY_AVAILABLE or self._propagator is None:
            return None, None

        # Extract OpenTelemetry context
        otel_context = self._propagator.extract(headers)

        # Extract B-OS trace context
        bos_trace_id = headers.get("X-BOS-Trace-ID")
        bos_root_span = headers.get("X-BOS-Root-Span", "unknown")

        trace_context = None
        if bos_trace_id:
            trace_context = TraceContext(trace_id=bos_trace_id, root_span=bos_root_span)

        return otel_context, trace_context

    def link_trace_context(
        self,
        otel_span: OTelSpanContext,
        trace_context: TraceContext,
    ) -> None:
        """Link an OpenTelemetry span with a B-OS TraceContext.

        Args:
            otel_span: The OpenTelemetry span context
            trace_context: The B-OS TraceContext to link with
        """
        if not _OPENTELEMETRY_AVAILABLE or otel_span.span is None:
            return

        # Add B-OS trace attributes to the span
        otel_span.span.set_attribute("bos.trace_id", trace_context.trace_id)
        otel_span.span.set_attribute("bos.root_span", trace_context.root_span)
        otel_span.span.set_attribute("bos.span_count", len(trace_context.spans))

        # Link each span
        for idx, span in enumerate(trace_context.spans):
            otel_span.span.set_attribute(f"bos.span.{idx}.name", span.name)
            otel_span.span.set_attribute(f"bos.span.{idx}.duration_ms", span.duration_ms)

    def shutdown(self) -> None:
        """Shutdown the tracer provider and flush all spans."""
        if self._tracer_provider:
            self._tracer_provider.shutdown()
            self._initialized = False
            logger.info("OpenTelemetry shutdown complete")

    @property
    def is_available(self) -> bool:
        """Check if OpenTelemetry is available."""
        return _OPENTELEMETRY_AVAILABLE and self._initialized

    @property
    def current_span(self) -> OTelSpanContext | None:
        """Get the current OpenTelemetry span context."""
        return _current_otel_span.get()


# Convenience decorator for automatic tracing
def traced(
    operation_name: str | None = None,
    **attributes: str,
) -> Callable:
    """Decorator to automatically trace a function or method.

    Args:
        operation_name: Name for the span (defaults to function name)
        **attributes: Additional span attributes

    Example:
        @traced("bos://D-Memory/store")
        def store_memory(data):
            ...
    """

    def decorator(func: Callable) -> Callable:
        def wrapper(*args: object, **kwargs: object) -> object:
            tracer = _global_tracer
            if tracer is None:
                return func(*args, **kwargs)

            name = operation_name or func.__name__
            span_ctx = tracer.start_span(name, **attributes)

            try:
                result = func(*args, **kwargs)
                tracer.end_span(span_ctx, success=True)
                return result
            except Exception:
                tracer.end_span(span_ctx, success=False)
                raise

        return wrapper

    return decorator


# Global tracer instance
_global_tracer: DistributedTracing | None = None


def init_global_tracer(config: TracingConfig | None = None) -> DistributedTracing:
    """Initialize the global distributed tracer.

    Args:
        config: Optional tracing configuration

    Returns:
        The initialized DistributedTracing instance
    """
    global _global_tracer
    _global_tracer = DistributedTracing(config)
    return _global_tracer


def get_global_tracer() -> DistributedTracing | None:
    """Get the global distributed tracer instance."""
    return _global_tracer
