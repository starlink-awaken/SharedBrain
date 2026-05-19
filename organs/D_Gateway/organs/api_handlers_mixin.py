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
# Api Handlers Mixin ≡ Handler
# 内涵 ≝ {Api, Handlers, Mixin}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ApiHandlersMixin)}
# 功能 ⊢ {Api_Handlers, Handlers_Mixin, Mixin_Init}
# =============================================================================



import hmac
import importlib
import logging
import os
import socket
from threading import Lock
from typing import Any, Protocol

from aiohttp import web  # pyright: ignore[reportMissingImports]

from .api_types import APIRequest, APIResponse, APIRoute, HTTPMethod  # noqa: F401

try:
    from organs.D_Gateway.organs.api_gateway import _get_cluster_key  # noqa: PLC0415
except ImportError:
    import os as _os

    def _get_cluster_key() -> str:
        key = _os.environ.get("BOS_CLUSTER_KEY")
        if not key:
            raise ValueError("BOS_CLUSTER_KEY is required")
        return key


_log = logging.getLogger(__name__)


class _GatewayHandlersSelf(Protocol):
    _metrics_lock: Lock
    metrics: dict[str, int]

    def health_check(self) -> dict[str, Any]: ...


def _get_fact_graph_class() -> type[Any]:
    """Load D-Memory FactGraph lazily to avoid direct cross-organ imports."""
    try:
        module = importlib.import_module("organs.D_Memory.organs.fact_graph")
        return module.FactGraph
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("D-Memory FactGraph unavailable") from exc


class _APIHandlersMixin:
    """Request handler methods extracted from APIGateway.

    Provides: handshake_handler, task_dispatch_handler, fact_graph_query_handler,
    swarm_nodes_handler, _metrics_handler, _health_handler.
    Mixed into APIGateway.
    """

    async def handshake_handler(self: _GatewayHandlersSelf, request: APIRequest) -> APIResponse:
        """处理来自其他节点的灵魂握手请求 (Phase 1 Task 2)"""
        try:
            from .soul_handshake import SoulHandshake

            # 假设网关启动时设置了本地 Node ID
            local_node_id = os.environ.get("BOS_NODE_ID", socket.gethostname())
            handshaker = SoulHandshake(node_id=local_node_id)

            payload = request.body if isinstance(request.body, dict) else {}
            result = handshaker.verify_handshake(payload)
            return APIResponse.ok(result, message="Handshake verified")
        except ValueError as e:
            return APIResponse.error(str(e), status_code=401, code="auth_failed")
        except (TypeError, AttributeError, RuntimeError) as e:
            _log.exception("soul_handshake handler error: %s", e)
            return APIResponse.error(str(e), status_code=500)

    async def task_dispatch_handler(self: _GatewayHandlersSelf, request: APIRequest) -> APIResponse:
        """Handle a task delegated from a remote node.

        Authenticates the caller using the ``BOS_CLUSTER_KEY`` env var via a
        timing-safe ``hmac.compare_digest`` comparison to prevent timing attacks.

        Args:
            request: Incoming API request with ``Authorization`` header and JSON body.

        Returns:
            :class:`APIResponse` with dispatch result or error.
        """
        try:
            expected_key = _get_cluster_key()
        except ValueError as exc:
            _log.error("task_dispatch_handler: cluster key not configured: %s", exc)
            return APIResponse.error(
                "Server misconfiguration", status_code=500, code="internal_error"
            )

        auth_header = request.headers.get("Authorization", "")
        provided_key = auth_header[len("Bearer ") :] if auth_header.startswith("Bearer ") else ""
        if not hmac.compare_digest(provided_key, expected_key):
            return APIResponse.error("Invalid Cluster Key", status_code=401, code="auth_failed")

        try:
            payload = request.body or {}
            _log.info(
                "task_dispatch_handler: received remote task intent=%s",
                payload.get("intent", "Unknown"),
            )
            return APIResponse.ok(
                {
                    "status": "COMPLETED",
                    "result": "Remote execution simulated successfully",
                    "task_id": payload.get("task_id", "unknown"),
                }
            )
        except (TypeError, KeyError, AttributeError) as e:
            return APIResponse.error(str(e), status_code=500, code="internal_error")

    async def fact_graph_query_handler(self: _GatewayHandlersSelf, request: APIRequest) -> APIResponse:
        """Handle a federated FactGraph query from a remote node.

        Authenticates using ``BOS_CLUSTER_KEY`` (timing-safe comparison) and
        delegates to the D-Memory ``FactGraph`` module.

        Args:
            request: Incoming API request with ``Authorization`` header and optional
                ``entity`` query param.

        Returns:
            :class:`APIResponse` with subgraph data or error.
        """
        try:
            expected_key = _get_cluster_key()
        except ValueError as exc:
            _log.error("fact_graph_query_handler: cluster key not configured: %s", exc)
            return APIResponse.error(
                "Server misconfiguration", status_code=500, code="internal_error"
            )

        auth_header = request.headers.get("Authorization", "")
        provided_key = auth_header[len("Bearer ") :] if auth_header.startswith("Bearer ") else ""
        if not hmac.compare_digest(provided_key, expected_key):
            return APIResponse.error("Invalid Cluster Key", status_code=401, code="auth_failed")

        try:
            FactGraph = _get_fact_graph_class()
            fg = FactGraph()

            entity = request.query_params.get("entity", "")

            if entity:
                results = fg.query_subgraph(entity, max_depth=1)
            else:
                results = {"nodes": [], "edges": []}

            _log.info("fact_graph_query_handler: federation query entity=%s", entity)
            return APIResponse.ok(results)

        except (ImportError, TypeError, ValueError, AttributeError, RuntimeError) as e:
            return APIResponse.error(str(e), status_code=500, code="internal_error")

    async def swarm_nodes_handler(self: _GatewayHandlersSelf, request: APIRequest) -> APIResponse:
        """返回本地 NodeRegistry 中发现的节点列表"""
        try:
            registry_module = importlib.import_module("nucleus.Z_Microkernel.organs.node_registry")
            Registry = registry_module.Registry
            nodes = Registry.get_active_nodes()
            return APIResponse.ok({"nodes": nodes})
        except (ImportError, TypeError, AttributeError, RuntimeError) as e:
            return APIResponse.error(str(e), status_code=500)

    async def _metrics_handler(self: _GatewayHandlersSelf, request: web.Request) -> web.Response:
        """Expose Prometheus-compatible metrics at ``/metrics``.

        Returns a ``text/plain`` body in the Prometheus exposition format so
        that a Prometheus scraper (or ``curl``) can collect gateway metrics
        without any additional library dependency.

        Metrics exposed:
        - ``bos_gateway_requests_total`` (counter)
        - ``bos_gateway_errors_total`` (counter)
        - ``bos_gateway_active_connections`` (gauge)
        - ``bos_gateway_uptime_seconds`` (gauge)
        """
        with self._metrics_lock:
            m = dict(self.metrics)
        h = self.health_check()
        lines = [
            "# HELP bos_gateway_requests_total Total requests processed",
            "# TYPE bos_gateway_requests_total counter",
            f"bos_gateway_requests_total {m.get('requests_total', 0)}",
            "# HELP bos_gateway_errors_total Total errors",
            "# TYPE bos_gateway_errors_total counter",
            f"bos_gateway_errors_total {m.get('requests_error', 0)}",
            "# HELP bos_gateway_active_connections Current active connections",
            "# TYPE bos_gateway_active_connections gauge",
            f"bos_gateway_active_connections {m.get('active_connections', 0)}",
            "# HELP bos_gateway_uptime_seconds Gateway uptime in seconds",
            "# TYPE bos_gateway_uptime_seconds gauge",
            f"bos_gateway_uptime_seconds {h.get('uptime_seconds', 0)}",
        ]
        return web.Response(text="\n".join(lines) + "\n", content_type="text/plain")

    async def _health_handler(self: _GatewayHandlersSelf, request: web.Request) -> web.Response:
        """Expose JSON health status at ``/health``.

        Returns HTTP 200 with ``{"status": "ok"}`` when all components are
        healthy, or HTTP 503 with ``{"status": "degraded"}`` otherwise.
        """
        import json as _json

        data = self.health_check()
        status_code = 200 if data.get("status") == "ok" else 503
        return web.Response(
            text=_json.dumps(data),
            content_type="application/json",
            status=status_code,
        )
