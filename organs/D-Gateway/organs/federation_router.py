"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: D-Gateway/rules/federation_protocol.md
Layer: L3
Summary: 'FederationRouter — HTTP-based cross-node message routing with circuit-breaker.'
---
"""
# 🌐 Federation Router (M3-T1)
# 职责: 将 MessageEnvelope 跨网络转发到远程 BOS 节点；
#       带 5-fail → 30s OPEN 熔断器保护。

from __future__ import annotations

import asyncio
import json
import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Node registry entry
# ---------------------------------------------------------------------------


@dataclass
class NodeRecord:
    node_id: str
    endpoint: str  # e.g. "http://host:8080"
    capabilities: list[str] = field(default_factory=list)
    registered_at: float = field(default_factory=time.time)


# ---------------------------------------------------------------------------
# Per-node circuit-breaker
# ---------------------------------------------------------------------------


@dataclass
class _CircuitBreaker:
    failure_count: int = 0
    open_until: float = 0.0
    FAILURE_THRESHOLD: int = 5
    OPEN_DURATION_S: float = 30.0
    # Lock excluded from eq/repr so dataclass comparison stays simple
    _lock: threading.Lock = field(
        default_factory=threading.Lock, compare=False, repr=False
    )

    def can_execute(self) -> bool:
        if self.open_until and time.monotonic() < self.open_until:
            return False
        return True

    def record_success(self) -> None:
        with self._lock:
            self.failure_count = 0
            self.open_until = 0.0

    def record_failure(self) -> None:
        with self._lock:
            self.failure_count += 1
            if self.failure_count >= self.FAILURE_THRESHOLD:
                self.open_until = time.monotonic() + self.OPEN_DURATION_S
                _log.warning("Circuit breaker OPEN for %s seconds", self.OPEN_DURATION_S)


# ---------------------------------------------------------------------------
# FederationRouter
# ---------------------------------------------------------------------------


class FederationRouter:
    """
    Route MessageEnvelopes to remote BOS nodes via HTTP POST.

    Endpoint contract:
        POST {node_endpoint}/synapse/accept
        Body: JSON serialisation of MessageEnvelope.to_dict() / dataclass asdict()
        Response: JSON Receipt
    """

    def __init__(self, http_client=None, timeout_s: float = 10.0):
        """
        Args:
            http_client: Injected async HTTP client (must have .post() coroutine).
                         Defaults to httpx.AsyncClient() if httpx is available,
                         or a best-effort stdlib fallback otherwise.
            timeout_s:   Per-request timeout in seconds.
        """
        self._nodes: dict[str, NodeRecord] = {}
        self._breakers: dict[str, _CircuitBreaker] = {}
        self._http = http_client
        self._timeout = timeout_s

    # ── Node management ───────────────────────────────────────────────────────

    def register_node(
        self, node_id: str, endpoint: str, capabilities: list[str] | None = None
    ) -> None:
        """Register (or update) a remote node."""
        self._nodes[node_id] = NodeRecord(
            node_id=node_id,
            endpoint=endpoint.rstrip("/"),
            capabilities=capabilities or [],
        )
        if node_id not in self._breakers:
            self._breakers[node_id] = _CircuitBreaker()
        _log.debug("Registered node %s → %s", node_id, endpoint)

    def unregister_node(self, node_id: str) -> bool:
        removed = self._nodes.pop(node_id, None)
        self._breakers.pop(node_id, None)
        return removed is not None

    def list_nodes(self) -> list[NodeRecord]:
        return list(self._nodes.values())

    # ── Routing ───────────────────────────────────────────────────────────────

    async def route_to_node(self, node_id: str, envelope: Any) -> dict[str, Any]:
        """
        Forward *envelope* to remote node and return the JSON receipt dict.

        Args:
            node_id:  Registered node identifier.
            envelope: MessageEnvelope (or any dict-serialisable object).

        Returns:
            Receipt dict from remote, or error dict on failure.
        """
        record = self._nodes.get(node_id)
        if record is None:
            return {"status": "error", "error": f"Unknown node: {node_id}"}

        cb = self._breakers[node_id]
        if not cb.can_execute():
            return {"status": "error", "error": f"Circuit breaker OPEN for node {node_id}"}

        url = f"{record.endpoint}/synapse/accept"
        try:
            payload = self._serialise(envelope)
            response = await self._post(url, payload)
            cb.record_success()
            return response
        except (OSError, ConnectionError, asyncio.TimeoutError) as exc:
            cb.record_failure()
            _log.warning("Route to node %s failed: %s", node_id, exc)
            return {"status": "error", "error": str(exc)}

    def route_to_node_sync(self, node_id: str, envelope: Any) -> dict[str, Any]:
        """Synchronous wrapper — safe to call from both sync and async contexts."""
        coro = self.route_to_node(node_id, envelope)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop and loop.is_running():
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, coro).result()
        return asyncio.run(coro)

    # ── Health check ──────────────────────────────────────────────────────────

    async def health_check(self, node_id: str) -> bool:
        """Ping node's /health endpoint. Returns True if 2xx."""
        record = self._nodes.get(node_id)
        if record is None:
            return False
        url = f"{record.endpoint}/health"
        try:
            resp = await self._post(url, {}, method="GET")
            return resp.get("status") != "error"
        except (OSError, ConnectionError, asyncio.TimeoutError):
            return False

    # ── Internal HTTP ─────────────────────────────────────────────────────────

    @staticmethod
    def _serialise(envelope: Any) -> dict:
        if hasattr(envelope, "__dict__"):
            return {k: v for k, v in envelope.__dict__.items() if not k.startswith("_")}
        if isinstance(envelope, dict):
            return envelope
        return {"payload": str(envelope)}

    async def _post(self, url: str, payload: dict, method: str = "POST") -> dict:
        """Perform HTTP request; uses httpx if available, else urllib fallback."""
        if self._http is not None:
            # Injected client (test doubles or httpx.AsyncClient)
            if method == "GET":
                resp = await self._http.get(url, timeout=self._timeout)
            else:
                resp = await self._http.post(url, json=payload, timeout=self._timeout)
            if hasattr(resp, "json"):
                return resp.json()
            return resp

        # stdlib urllib fallback (sync, wrapped in executor)
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._urllib_post, url, payload, method)

    def _urllib_post(self, url: str, payload: dict, method: str) -> dict:
        import urllib.request

        data = json.dumps(payload).encode() if method == "POST" else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                return json.loads(resp.read().decode())
        except Exception as exc:
            raise RuntimeError(f"HTTP {method} {url} failed: {exc}") from exc
