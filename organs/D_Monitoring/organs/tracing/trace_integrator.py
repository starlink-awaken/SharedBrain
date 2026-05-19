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
# Trace Integrator ≡ Module
# 内涵 ≝ {Trace, Integrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TraceIntegrator)}
# 功能 ⊢ {Trace_Integrator, Init_Trace, Validate_Integrator}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [tracing, aop, integration, pipeline, uri-router]
---

TraceIntegrator — AOP bridge between TraceContext and the D-Monitoring pipeline.

Provides on_request_start() / on_request_end() lifecycle hooks designed for
non-invasive injection into uri_router.py's route() / call() methods.

Wire-in pattern (uri_router.py):
    _trace_integrator = TraceIntegrator()   # module-level singleton

    async def call(self, uri, params=None, _token=None):
        trace = _trace_integrator.on_request_start(str(uuid.uuid4()), uri)
        error = None
        try:
            result = await _original_call(uri, params, _token)
            return result
        except Exception as e:
            error = str(e)
            raise
        finally:
            _trace_integrator.on_request_end(trace, error is None, error)
"""


import time
import uuid

from nucleus.Z_Spore.interfaces.trace_context import TraceContext, TraceSpan
from organs.D_Monitoring.organs.alerting.alert_router import AlertRouter
from organs.D_Monitoring.organs.exporters.metrics_collector import MetricsCollector
from organs.D_Monitoring.organs.slos.slo_recorder import SLORecorder

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


# Minimum samples before triggering alert evaluation (avoids noise at startup)
_MIN_SAMPLES_FOR_ALERT = 10


class TraceIntegrator(BaseMembrane):
    """AOP bridge: TraceContext lifecycle → MetricsCollector → SLORecorder → AlertRouter.

    Designed as a lightweight singleton to be injected at the uri_router boundary.

    Args:
        metrics_db: Path for MetricsCollector SQLite DB.
        slo_db:     Path for SLORecorder SQLite DB.
        alerts_db:  Path for AlertRouter SQLite DB.
    """

    def __init__(
        self,
        metrics_db: str = "data/db/organs/monitoring/metrics.db",
        slo_db: str = "data/db/organs/monitoring/slo.db",
        alerts_db: str = "data/db/organs/monitoring/alerts.db",
    ) -> None:
        super().__init__()
        self.metrics_collector = MetricsCollector(db_path=metrics_db)
        self.slo_recorder = SLORecorder(db_path=slo_db)
        self.alert_router = AlertRouter(db_path=alerts_db)

    # ------------------------------------------------------------------
    # Public lifecycle hooks
    # ------------------------------------------------------------------

    def on_request_start(
        self,
        trace_id: str,
        endpoint: str,
        role_id: str | None = None,
    ) -> TraceContext:
        """Create and start a TraceContext for an incoming request.

        Args:
            trace_id: Trace identifier (use UUID or request ID).  If empty,
                      a fresh UUID is generated.
            endpoint: The request URI / endpoint being handled.
            role_id:  Optional role making the request (stored in span tags).

        Returns:
            A :class:`TraceContext` with an active root span.
        """
        if not trace_id:
            trace_id = str(uuid.uuid4())

        ctx = TraceContext(trace_id=trace_id, root_span=endpoint)

        tags: dict[str, str] = {
            "endpoint": endpoint,
            "started_at_wall": str(time.time()),
        }
        if role_id:
            tags["role_id"] = role_id

        span = TraceSpan(
            span_id=str(uuid.uuid4())[:8],
            name=endpoint,
            started_at=time.monotonic(),
            tags=tags,
        )
        ctx.spans.append(span)
        return ctx

    def on_request_end(
        self,
        trace: TraceContext,
        success: bool,
        error: str | None = None,
    ) -> None:
        """Finish a trace and push it through the monitoring pipeline.

        1. Finishes all open spans.
        2. Calls MetricsCollector.collect(trace).
        3. Calls SLORecorder.record(...).
        4. Optionally calls AlertRouter.evaluate(...) when stats are available.

        Args:
            trace:   The TraceContext returned by on_request_start().
            success: Whether the request completed without error.
            error:   Optional error message (stored in span tags).
        """
        now = time.monotonic()

        # Finish all open spans
        for span in trace.spans:
            if span.ended_at is None:
                span.ended_at = now
            if not success:
                span.tags["success"] = "false"
            if error:
                span.tags["error"] = error[:200]  # truncate long stack traces

        if not trace.spans:
            # Nothing to record for empty traces
            return

        # Compute latency from first span
        first_span = trace.spans[0]
        latency_ms = first_span.duration_ms

        endpoint = trace.root_span

        # 1. Persist raw metrics
        self.metrics_collector.collect(trace)

        # 2. Record SLO observation (FIXES TD-015)
        self.slo_recorder.record(endpoint, latency_ms, success)

        # 3. Evaluate alerts when enough data exists
        stats = self.metrics_collector.get_stats(endpoint, window_minutes=5)
        if stats is not None and stats.sample_count >= _MIN_SAMPLES_FOR_ALERT:
            slo_statuses = self.slo_recorder.get_slo_status(window_minutes=5)
            slo_status = slo_statuses.get(endpoint)
            if slo_status is not None:
                self.alert_router.evaluate(stats, slo_status)
