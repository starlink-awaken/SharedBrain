"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L3
Summary: 'FederationRouter — HTTP-based cross-node message routing with circuit-breaker and BOS-URI routing decisions.'
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Federation Router ≡ Router
# 内涵 ≝ {Federation, Router}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, FederationRouter)}
# 功能 ⊢ {Federation_Router, Init_Federation, Validate_Router}
# =============================================================================
# 🌐 Federation Router (M3-T1)
# 职责: 将 MessageEnvelope 跨网络转发到远程 BOS 节点；
#       带 5-fail → 30s OPEN 熔断器保护。
import asyncio
import json
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from nucleus.Z_Microkernel.organs.async_utils import run_sync
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Metrics — fallback to an in-process counter when bos_daemon is unavailable
# ---------------------------------------------------------------------------

try:
    from bos_daemon.main import metrics as _metrics  # type: ignore[import]
except ImportError:  # pragma: no cover

    class _CounterFallback(dict):  # type: ignore[no-redef]
        """Simple defaultdict-like counter for offline metrics fallback."""

        def __missing__(self, key: str) -> int:
            self[key] = 0
            return 0

    class _MetricsFallback:  # type: ignore[no-redef]
        def __init__(self) -> None:
            self._c: _CounterFallback = _CounterFallback()

        def increment(self, name: str, value: int = 1, labels: dict | None = None) -> None:
            self._c[name] += value

        def gauge(self, name: str, value: float) -> None:
            pass

        def snapshot(self) -> dict:
            return dict(self._c)

    _metrics = _MetricsFallback()


# ---------------------------------------------------------------------------
# Lightweight request trace context
# ---------------------------------------------------------------------------


class _RequestTrace(BaseMembrane):
    """Lightweight request trace context for observability."""

    __slots__ = ("trace_id", "start_time", "operation", "labels")

    def __init__(self, operation: str, **labels: Any) -> None:
        super().__init__()
        self.trace_id = str(uuid.uuid4())[:8]
        self.start_time = time.monotonic()
        self.operation = operation
        self.labels = labels

    def finish(self, status: str = "ok") -> float:
        """Log the trace and return elapsed time in milliseconds."""
        elapsed_ms = round((time.monotonic() - self.start_time) * 1000, 2)
        _log.info(
            "[trace:%s] %s status=%s elapsed_ms=%s %s",
            self.trace_id,
            self.operation,
            status,
            elapsed_ms,
            " ".join(f"{k}={v}" for k, v in self.labels.items()),
        )
        return elapsed_ms

__all__ = [
    "FederationRouter",
    "NodeRecord",
    "RemoteNode",
    "RoutingDecision",
    "_RequestTrace",
    "_metrics",
]

# ---------------------------------------------------------------------------
# J1: try-import ParsedBOSURI — optional cross-node URI support
# ---------------------------------------------------------------------------

try:
    from nucleus.interfaces.bos_uri import ParsedBOSURI  # noqa: F401
    from nucleus.interfaces.bos_uri import parse_bos_uri as _parse_bos_uri
except ImportError:  # pragma: no cover
    ParsedBOSURI = None  # type: ignore[misc,assignment]
    _parse_bos_uri = None  # type: ignore[assignment]


@runtime_checkable
class AsyncHTTPClient(Protocol, BaseMembrane):
    """Protocol for an injectable async HTTP client (e.g. httpx.AsyncClient)."""

    async def post(self, url: str, json: dict, timeout: float) -> Any: ...  # noqa: D102
    async def get(self, url: str, timeout: float) -> Any: ...  # noqa: D102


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
# J2: RemoteNode + RoutingDecision — BOS-URI routing decision layer
# ---------------------------------------------------------------------------


@dataclass
class RemoteNode:
    """Lightweight descriptor for a remote federation peer."""

    node_id: str
    endpoint: str  # e.g. "http://peer-host:8080"
    online: bool = True
    capabilities: list[str] = field(default_factory=list)
    latency_ms: float = 50.0  # estimated round-trip latency


@dataclass
class RoutingDecision:
    """Result of FederationRouter.route()."""

    local: bool  # True = execute locally
    target_node: RemoteNode | None  # None when local
    reason: str  # "local_preferred" | "remote_capable" | "local_fallback"
    estimated_latency_ms: float


# ---------------------------------------------------------------------------
# Per-node circuit-breaker
# ---------------------------------------------------------------------------


@dataclass
class _CircuitBreaker:
    """Per-node circuit breaker with half-open recovery.

    States:
        CLOSED    — normal operation; ``can_execute()`` returns True.
        OPEN      — tripped after FAILURE_THRESHOLD consecutive failures;
                    blocks execution for OPEN_DURATION_S seconds.
        HALF-OPEN — after OPEN_DURATION_S has elapsed the next call is
                    permitted so the breaker can self-heal on success.

    Thread-safety: ``can_execute()``, ``record_success()``, and
    ``record_failure()`` are all protected by an internal ``threading.Lock``
    so multiple threads routing to the same node do not race on shared state.
    """

    failure_count: int = 0
    open_until: float = 0.0
    # Trip after this many consecutive failures (OPEN transition).
    FAILURE_THRESHOLD: int = 5
    # Hold OPEN for this many seconds before entering HALF-OPEN state.
    OPEN_DURATION_S: float = 30.0
    # Lock excluded from eq/repr so dataclass comparison stays simple.
    _lock: threading.Lock = field(
        default_factory=threading.Lock, compare=False, repr=False
    )
    # Allows exactly one probe request when entering HALF-OPEN state.
    _half_open_allowed: bool = field(default=True, compare=False, repr=False)

    def can_execute(self) -> bool:
        """Return True when the breaker allows a request to proceed."""
        with self._lock:
            if not self.open_until:
                return True  # CLOSED — normal operation
            if time.monotonic() < self.open_until:
                return False  # Still OPEN — reject the call
            # HALF-OPEN: permit exactly one probe request at a time.
            if self._half_open_allowed:
                self._half_open_allowed = False
                return True
            return False  # Another probe already in-flight — wait

    def record_success(self) -> None:
        with self._lock:
            # Reset to CLOSED state: clear failure count and open sentinel.
            self.failure_count = 0
            self.open_until = 0.0
            self._half_open_allowed = True

    def record_failure(self) -> None:
        with self._lock:
            self.failure_count += 1
            # Trip to OPEN once we hit the failure threshold.
            if self.failure_count >= self.FAILURE_THRESHOLD:
                self.open_until = time.monotonic() + self.OPEN_DURATION_S
                self._half_open_allowed = True  # Reset probe gate for next HALF-OPEN window
                _log.warning("Circuit breaker OPEN for %s seconds", self.OPEN_DURATION_S)


# ---------------------------------------------------------------------------
# FederationRouter
# ---------------------------------------------------------------------------


class FederationRouter(BaseMembrane):
    """
    Route MessageEnvelopes to remote BOS nodes via HTTP POST.

    Endpoint contract:
        POST {node_endpoint}/synapse/accept
        Body: JSON serialisation of MessageEnvelope.to_dict() / dataclass asdict()
        Response: JSON Receipt
    """

    def __init__(self, http_client: AsyncHTTPClient | None = None, timeout_s: float = 10.0) -> None:
        """
        Args:
            http_client: Injected async HTTP client (must satisfy :class:`AsyncHTTPClient`).
                         Defaults to a best-effort stdlib urllib fallback if omitted.
            timeout_s:   Per-request timeout in seconds.
        """
        super().__init__(metadata_path="organs/D-Gateway/organs/federation_router.py")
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
        trace = _RequestTrace("route_to_node", node_id=node_id)

        record = self._nodes.get(node_id)
        if record is None:
            trace.finish("error")
            _metrics.increment("gateway.errors_total", labels={"type": "unknown_node"})
            return {"status": "error", "error": f"Unknown node: {node_id}"}

        cb = self._breakers[node_id]
        if not cb.can_execute():
            trace.finish("circuit_open")
            _metrics.increment("gateway.errors_total", labels={"type": "circuit_open"})
            return {"status": "error", "error": f"Circuit breaker OPEN for node {node_id}"}

        url = f"{record.endpoint}/synapse/accept"
        try:
            payload = self._serialise(envelope)
            response = await self._post(url, payload)
            cb.record_success()
            _metrics.increment("gateway.messages_routed")
            trace.finish("ok")
            return response
        except (TimeoutError, OSError, ConnectionError) as exc:
            cb.record_failure()
            _metrics.increment("gateway.errors_total", labels={"type": "federation"})
            trace.finish("error")
            _log.warning("Route to node %s failed: %s", node_id, exc)
            return {"status": "error", "error": str(exc)}

    def route_to_node_sync(self, node_id: str, envelope: Any) -> dict[str, Any]:
        """Synchronous wrapper — safe to call from both sync and async contexts.

        Delegates to :func:`nucleus.Z_Microkernel.organs.async_utils.run_sync`
        which transparently handles nested-loop scenarios (e.g. Jupyter, FastAPI)
        by spinning the coroutine in a worker thread when a loop is already running.
        """
        return run_sync(self.route_to_node(node_id, envelope))

    # ── Health check ──────────────────────────────────────────────────────────

    def router_health_check(self) -> dict:
        """Return a snapshot of this router's health for observability / monitoring.

        Returns a dict with:
        - ``status``: ``"healthy"`` or ``"degraded"`` (if any circuit breaker is OPEN).
        - ``nodes_registered``: number of currently registered remote nodes.
        - ``circuit_breakers``: mapping of node_id → breaker state string
          (``"closed"``, ``"open"``, or ``"half-open"``).
        - ``redis_available``: ``True``/``False`` if a message queue is attached,
          ``None`` otherwise.
        """
        breaker_states: dict[str, str] = {}
        for node_id, cb in self._breakers.items():
            with cb._lock:
                if not cb.open_until:
                    state = "closed"
                elif time.monotonic() < cb.open_until:
                    state = "open"
                else:
                    state = "half-open"
            breaker_states[node_id] = state

        redis_available: bool | None = None
        mq = getattr(self, "_message_queue", None)
        if mq is not None:
            redis_available = bool(getattr(mq, "is_available", False))

        degraded = any(s == "open" for s in breaker_states.values())
        return {
            "status": "degraded" if degraded else "healthy",
            "nodes_registered": len(self._nodes),
            "circuit_breakers": breaker_states,
            "redis_available": redis_available,
        }

    async def health_check(self, node_id: str) -> bool:
        """Ping node's /health endpoint. Returns True if 2xx."""
        trace = _RequestTrace("health_check", node_id=node_id)
        record = self._nodes.get(node_id)
        if record is None:
            trace.finish("error")
            return False
        url = f"{record.endpoint}/health"
        try:
            resp = await self._post(url, {}, method="GET")
            ok = resp.get("status") != "error"
            trace.finish("ok" if ok else "degraded")
            return ok
        except (TimeoutError, OSError, ConnectionError):
            trace.finish("error")
            return False

    # ── Internal HTTP ─────────────────────────────────────────────────────────

    @staticmethod
    def _serialise(envelope: Any) -> dict:
        """Convert *envelope* to a plain JSON-serialisable dict.

        Resolution order:
        1. Objects exposing ``__dict__`` — public attributes are extracted
           (keys starting with ``_`` are excluded to avoid leaking private
           state like ``_lock`` or ``_cache``).
        2. Plain ``dict`` — returned unchanged.
        3. Primitive scalars (``str``, ``int``, ``float``, ``bool``) and
           ``list`` — wrapped as ``{"value": data}`` so the caller always
           receives a dict.
        4. Everything else — raises :exc:`TypeError` with the type name so
           callers receive a structured, actionable error message.

        Raises:
            TypeError: if *envelope* is of a type that cannot be serialised
                       (i.e. does not match any of the four resolution rules
                       above).
        """
        if hasattr(envelope, "__dict__"):
            return {k: v for k, v in envelope.__dict__.items() if not k.startswith("_")}
        if isinstance(envelope, dict):
            return envelope
        if isinstance(envelope, (str, int, float, bool, list)):
            return {"value": envelope}
        raise TypeError(f"cannot serialise {type(envelope).__name__}")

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

        # stdlib urllib fallback (sync, wrapped in a short-lived executor)
        from concurrent.futures import ThreadPoolExecutor

        loop = asyncio.get_running_loop()
        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="bos-fed-urllib") as executor:  # max_workers=1: single-request executor, avoids connection pool overhead
            return await loop.run_in_executor(executor, self._urllib_post, url, payload, method)

    def _urllib_post(self, url: str, payload: dict, method: str) -> dict:  # pragma: no cover
        import urllib.error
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
                if resp.status >= 400:
                    body = resp.read().decode("utf-8", errors="replace")
                    raise RuntimeError(f"HTTP {resp.status} from {url}: {body[:200]}")
                raw_body = resp.read().decode("utf-8", errors="replace")
                try:
                    return json.loads(raw_body)
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"HTTP {method} {url} returned non-JSON body ({exc}): {raw_body[:200]}"
                    ) from exc
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace") if hasattr(exc, "read") else ""
            raise RuntimeError(f"HTTP {exc.code} from {url}: {body[:200]}") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise RuntimeError(f"HTTP {method} {url} failed: {exc}") from exc

    # ── J2: BOS-URI Routing Decision ─────────────────────────────────────────

    def route(self, uri: Any, synapse_link: Any | None = None) -> RoutingDecision:
        """Decide whether to execute *uri* locally or forward to a remote node.

        Parameters
        ----------
        uri:
            A ``ParsedBOSURI`` instance (from ``nucleus.interfaces.bos_uri``).
        synapse_link:
            Optional SynapseLink / registry for discovering online remote nodes.

        Returns
        -------
        RoutingDecision
            ``local=True`` when node_id is absent or the target is offline.
        """
        # No node_id → local execution always
        node_id = getattr(uri, "node_id", None)
        if node_id is None:
            return RoutingDecision(
                local=True,
                target_node=None,
                reason="local_preferred",
                estimated_latency_ms=0.0,
            )

        # Look up the node in our registry
        node_record = self._nodes.get(node_id)
        if node_record is None:
            # Unknown node → fall back to local
            return RoutingDecision(
                local=True,
                target_node=None,
                reason="local_fallback",
                estimated_latency_ms=0.0,
            )

        # Check circuit-breaker state — treat OPEN as "offline"
        cb = self._breakers.get(node_id)
        node_online = True
        if cb is not None:
            with cb._lock:
                if cb.open_until and time.monotonic() < cb.open_until:
                    node_online = False

        if not node_online:
            return RoutingDecision(
                local=True,
                target_node=None,
                reason="local_fallback",
                estimated_latency_ms=0.0,
            )

        remote_node = RemoteNode(
            node_id=node_record.node_id,
            endpoint=node_record.endpoint,
            online=True,
            capabilities=node_record.capabilities,
        )
        return RoutingDecision(
            local=False,
            target_node=remote_node,
            reason="remote_capable",
            estimated_latency_ms=remote_node.latency_ms,
        )

    async def execute_remote(self, node: RemoteNode, uri: Any, payload: dict) -> dict:
        """Forward *payload* to a remote node via ``POST /synapse/execute``.

        Retries once on transient failure (timeout=5s per attempt).

        Parameters
        ----------
        node:
            Target ``RemoteNode`` descriptor.
        uri:
            ``ParsedBOSURI`` supplying domain/resource/action routing context.
        payload:
            Arbitrary dict to forward as JSON body.

        Returns
        -------
        dict
            JSON response from the remote node, or an error dict.
        """
        url = f"{node.endpoint.rstrip('/')}/synapse/execute"
        body: dict = {
            "domain": getattr(uri, "domain", ""),
            "resource": getattr(uri, "resource", ""),
            "action": getattr(uri, "action", "default"),
            "params": getattr(uri, "params", {}),
            "payload": payload,
        }

        for attempt in range(2):  # try once, retry once
            try:
                if self._http is not None:
                    resp = await self._http.post(url, json=body, timeout=5.0)
                    if hasattr(resp, "json"):
                        return resp.json()
                    return resp
                # urllib fallback
                import urllib.request

                data = json.dumps(body).encode()
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                loop = asyncio.get_running_loop()
                from concurrent.futures import ThreadPoolExecutor

                captured_req = req  # capture for closure

                def _do_post(r: Any = captured_req) -> dict:  # noqa: B008
                    with urllib.request.urlopen(r, timeout=5) as resp:
                        return json.loads(resp.read().decode())

                with ThreadPoolExecutor(max_workers=1) as exe:
                    return await loop.run_in_executor(exe, _do_post)
            except (TimeoutError, OSError, ConnectionError, RuntimeError) as exc:
                if attempt == 0:
                    _log.warning("execute_remote attempt 1 failed for %s: %s — retrying", node.node_id, exc)
                    continue
                _log.error("execute_remote both attempts failed for %s: %s", node.node_id, exc)
                return {"status": "error", "error": str(exc), "node_id": node.node_id}
        return {"status": "error", "error": "max retries exceeded", "node_id": node.node_id}
