from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Metrics collection for DHT Federation Router.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dht Federation Metrics ≡ Module
# 内涵 ≝ {Dht, Federation, Metrics}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DhtFederationMetrics)}
# 功能 ⊢ {Dht_Federation, Federation_Metrics, Metrics_Init}
# =============================================================================



import logging
import time
from dataclasses import dataclass
from typing import Any

from organs.D_Gateway.organs.dht_federation_router import (
    DHTFederationRouter,
    DHTNode,
)

_log = logging.getLogger(__name__)


@dataclass
class DHTFederationMetrics:
    """Metrics collector for DHT Federation Router.

    Attributes:
        request_count: Total routing requests
        local_routing_count: Requests routed locally
        forwarded_count: Requests forwarded to other nodes
        failed_count: Failed routing attempts
        routing_latency_sum: Sum of routing decision latencies
        forward_latency_sum: Sum of forward latencies
        node_join_count: Nodes that joined
        node_leave_count: Nodes that left
    """

    request_count: int = 0
    local_routing_count: int = 0
    forwarded_count: int = 0
    failed_count: int = 0
    routing_latency_sum: float = 0.0
    routing_latency_count: int = 0
    forward_latency_sum: float = 0.0
    forward_latency_count: int = 0
    node_join_count: int = 0
    node_leave_count: int = 0

    def record_request(
        self,
        local: bool,
        latency_ms: float,
        success: bool = True,
    ) -> None:
        """Record a routing request metric.

        Args:
            local: Whether request was routed locally
            latency_ms: Routing decision latency
            success: Whether routing succeeded
        """
        self.request_count += 1
        self.routing_latency_sum += latency_ms
        self.routing_latency_count += 1

        if local:
            self.local_routing_count += 1
        else:
            self.forwarded_count += 1

        if not success:
            self.failed_count += 1

    def record_forward(self, latency_ms: float) -> None:
        """Record a forward operation metric.

        Args:
            latency_ms: Forward latency
        """
        self.forward_latency_sum += latency_ms
        self.forward_latency_count += 1

    def record_node_join(self) -> None:
        """Record a node join event."""
        self.node_join_count += 1

    def record_node_leave(self) -> None:
        """Record a node leave event."""
        self.node_leave_count += 1

    @property
    def avg_routing_latency(self) -> float:
        """Average routing latency in milliseconds."""
        if self.routing_latency_count == 0:
            return 0.0
        return self.routing_latency_sum / self.routing_latency_count

    @property
    def avg_forward_latency(self) -> float:
        """Average forward latency in milliseconds."""
        if self.forward_latency_count == 0:
            return 0.0
        return self.forward_latency_sum / self.forward_latency_count

    @property
    def local_routing_ratio(self) -> float:
        """Ratio of local to forwarded requests."""
        if self.request_count == 0:
            return 0.0
        return self.local_routing_count / self.request_count

    @property
    def failure_rate(self) -> float:
        """Routing failure rate."""
        if self.request_count == 0:
            return 0.0
        return self.failed_count / self.request_count

    def to_dict(self) -> dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            "request_count": self.request_count,
            "local_routing_count": self.local_routing_count,
            "forwarded_count": self.forwarded_count,
            "failed_count": self.failed_count,
            "avg_routing_latency_ms": round(self.avg_routing_latency, 3),
            "avg_forward_latency_ms": round(self.avg_forward_latency, 3),
            "local_routing_ratio": round(self.local_routing_ratio, 4),
            "failure_rate": round(self.failure_rate, 4),
            "node_join_count": self.node_join_count,
            "node_leave_count": self.node_leave_count,
        }


class InstrumentedDHTFederationRouter(DHTFederationRouter):
    """DHTFederationRouter with built-in metrics collection."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        """Initialize with metrics collection."""
        super().__init__(*args, **kwargs)
        self.metrics = DHTFederationMetrics()

    def find_responsible_node(self, domain: str, resource: str) -> DHTNode | None:
        """Find node with metrics."""
        start = time.perf_counter()
        result = super().find_responsible_node(domain, resource)
        elapsed_ms = (time.perf_counter() - start) * 1000

        is_local = result is not None and result.node_id == self._local_node_id
        self.metrics.record_request(
            local=is_local,
            latency_ms=elapsed_ms,
            success=result is not None,
        )

        return result

    async def _forward_to_node(
        self,
        node: DHTNode,
        domain: str,
        resource: str,
        action: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Forward with metrics."""
        start = time.perf_counter()
        try:
            result = await super()._forward_to_node(
                node, domain, resource, action, payload
            )
            return result
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            self.metrics.record_forward(elapsed_ms)

    def register_node(self, node: DHTNode) -> None:
        """Register with metrics."""
        super().register_node(node)
        self.metrics.record_node_join()

    def unregister_node(self, node_id: str) -> None:
        """Unregister with metrics."""
        super().unregister_node(node_id)
        self.metrics.record_node_leave()

    def get_metrics(self) -> dict[str, Any]:
        """Get current metrics."""
        return self.metrics.to_dict()


def get_router_metrics(router: DHTFederationRouter) -> dict[str, Any] | None:
    """Get metrics from a router if instrumented.

    Args:
        router: DHTFederationRouter instance

    Returns:
        Metrics dictionary or None if not instrumented
    """
    if isinstance(router, InstrumentedDHTFederationRouter):
        return router.get_metrics()
    return None
