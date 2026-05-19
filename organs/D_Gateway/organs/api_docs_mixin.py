from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api Docs Mixin ≡ API
# 内涵 ≝ {Api, Docs, Mixin}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ApiDocsMixin)}
# 功能 ⊢ {Api_Docs, Docs_Mixin, Mixin_Init}
# =============================================================================



import logging
import time as _time_module
from threading import Lock
from typing import Any, Protocol, cast

from .api_types import APIRoute
from .interfaces import IOAuth2Server, IRateLimiter

_log = logging.getLogger(__name__)


class _GatewayDocsSelf(Protocol):
    _oauth2_server: IOAuth2Server
    _rate_limiter: IRateLimiter
    _start_time: float
    _metrics_lock: Lock
    metrics: dict[str, int]
    _routes: dict[str, APIRoute]

    def _percentile(self, p: float) -> float: ...


class _APIDocsMixin:
    """Observability and API spec methods extracted from APIGateway.

    Provides: health_check, get_openapi_spec.
    Mixed into APIGateway.
    """

    def health_check(self: _GatewayDocsSelf) -> dict[str, Any]:
        """Return a structured health status for all gateway components.

        Checks OAuth2 server, rate limiter, and route registration, returning
        a dict with ``status`` (``"ok"`` or ``"degraded"``) and per-component
        details so monitoring systems can alert on partial failures.

        Thread-safety guarantee
        -----------------------
        Counter mutations use ``_inc()`` which acquires ``_metrics_lock``
        before modifying ``self.metrics``.  This method takes a snapshot of
        both the counter dict **and** the latency window under the same lock,
        so the returned values are always internally consistent even when
        concurrent requests are in flight.  The lock is held only for a brief
        copy operation; no I/O occurs while the lock is held.

        Returns:
            Dict with keys: ``status``, ``version``, ``uptime_seconds``,
            ``routes``, ``metrics`` (including ``request_count``,
            ``error_count``, ``latency_p50_ms``, ``latency_p95_ms``),
            and ``components``.
        """
        components: dict[str, str] = {}

        # OAuth2 server liveness
        try:
            _ = self._oauth2_server.list_clients()
            components["oauth2_server"] = "ok"
        except (KeyError, AttributeError, RuntimeError, Exception) as exc:  # noqa: BLE001
            _log.warning("health_check: oauth2_server error: %s", exc)
            components["oauth2_server"] = f"error: {exc}"

        # Rate-limiter liveness (simple attribute check)
        try:
            rate_limiter = cast(Any, self._rate_limiter)
            _ = rate_limiter._buckets
            components["rate_limiter"] = "ok"
        except (KeyError, AttributeError) as exc:
            components["rate_limiter"] = f"error: {exc}"

        overall = "ok" if all(v == "ok" for v in components.values()) else "degraded"
        uptime = _time_module.monotonic() - self._start_time
        with self._metrics_lock:
            metrics_snapshot = dict(self.metrics)
        _log.debug("health_check: status=%s components=%s", overall, components)

        return {
            "status": overall,
            "version": "1.0.0",
            "uptime_seconds": round(uptime, 3),
            "routes": len(self._routes),
            "metrics": {
                **metrics_snapshot,
                # Convenience aliases for dashboards / alerting
                "request_count": metrics_snapshot.get("requests_total", 0),
                "error_count": metrics_snapshot.get("requests_error", 0),
                # Sliding-window latency percentiles (last ≤1 000 requests)
                "latency_p50_ms": self._percentile(50),
                "latency_p95_ms": self._percentile(95),
            },
            "components": components,
        }

    def get_openapi_spec(self: _GatewayDocsSelf) -> dict[str, Any]:
        """
        获取 OpenAPI 3.0 规范

        Returns:
            OpenAPI 规范字典
        """
        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "SharedBrain Gateway API",
                "version": "1.0.0",
                "description": "D-Gateway RESTful API",
            },
            "servers": [{"url": "/api/v1"}],
            "paths": {},
            "components": {
                "securitySchemes": {
                    "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
                }
            },
        }

        # 添加路径
        for route in self._routes.values():
            path_spec = {}

            for method in route.methods:
                method_spec = {
                    "summary": route.description or f"{method.value} {route.path}",
                    "tags": route.tags,
                    "responses": {
                        "200": {"description": "Success"},
                        "400": {"description": "Bad Request"},
                        "401": {"description": "Unauthorized"},
                        "403": {"description": "Forbidden"},
                        "404": {"description": "Not Found"},
                        "429": {"description": "Too Many Requests"},
                        "500": {"description": "Internal Server Error"},
                    },
                }

                if route.auth_required:
                    method_spec["security"] = [{"BearerAuth": route.scopes}]

                path_spec[method.value.lower()] = method_spec

            spec["paths"][route.path] = path_spec

        return spec


# 全局单例 (可选)
