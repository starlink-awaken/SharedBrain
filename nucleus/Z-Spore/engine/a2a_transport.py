"""
---
Type: Transport
Status: ACTIVE
Version: 1.0.0
Owner: '@Marcus'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] A2A_TRANSPORT_LAYER"
Summary: "A2A Transport Layer - multi-tier frame delivery: in-process queue → HTTP → undelivered"
Tags:
  - a2a
  - transport
  - http
  - nucleus
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# A2A_Transport ≡ Delivery_Infrastructure
# 内涵 ≝ {InProcess, HTTP, Registry, Delivery}
# 外延 ≝ {t | t ∈ nucleus ∧ implements(t, A2ATransport)}
# 功能 ⊢ {RegisterEndpoint, LookupEndpoint, DeliverFrame}
# =============================================================================
"""
A2A Transport Layer

Implements multi-tier delivery for A2A JSON-RPC frames:

  Tier 1 — In-process asyncio queue (same-process agents, zero-copy)
  Tier 2 — HTTP POST to registered remote endpoint (cross-process/cross-node)
  Tier 3 — Undelivered: returns status dict for caller to handle

This module lives in the nucleus layer and MUST NOT import from organs.
HttpRPCRelay (also nucleus) is used for tier-2 delivery.
"""

import logging
import threading
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Thread-safe endpoint registry
# Maps agent_id → HTTP base URL for cross-process routing
# ---------------------------------------------------------------------------
_registry_lock = threading.Lock()
_endpoint_registry: dict[str, str] = {}


def register_endpoint(agent_id: str, url: str) -> None:
    """Register an HTTP endpoint URL for a remote agent.

    Args:
        agent_id: The logical agent identifier (matches A2A target_id).
        url:      HTTP base URL, e.g. "http://host:8080" (no trailing slash needed).
    """
    with _registry_lock:
        _endpoint_registry[agent_id] = url
    _log.debug("A2A transport: registered endpoint %s → %s", agent_id, url)


def unregister_endpoint(agent_id: str) -> None:
    """Remove a remote agent's HTTP endpoint registration."""
    with _registry_lock:
        _endpoint_registry.pop(agent_id, None)
    _log.debug("A2A transport: unregistered endpoint %s", agent_id)


def lookup_endpoint(agent_id: str) -> str | None:
    """Return the HTTP endpoint URL for *agent_id*, or ``None`` if not registered."""
    with _registry_lock:
        return _endpoint_registry.get(agent_id)


def list_endpoints() -> dict[str, str]:
    """Return a snapshot of all currently registered remote endpoints."""
    with _registry_lock:
        return dict(_endpoint_registry)


# ---------------------------------------------------------------------------
# Core delivery function
# ---------------------------------------------------------------------------


async def deliver_frame(target_id: str, frame: dict[str, Any]) -> dict[str, Any]:
    """Deliver a JSON-RPC frame to *target_id* using the best available transport.

    Delivery tiers (tried in order):

    1. **In-process asyncio queue** — requires the agent to be registered via
       ``message_transport.register_agent()``.  Zero-copy, lowest latency.

    2. **HTTP POST** — requires a URL to be registered via
       ``register_endpoint(target_id, url)``.  Uses ``HttpRPCRelay.call_remote()``
       to POST the frame to ``{url}/bos/rpc``.

    3. **Undelivered** — returns ``{"status": "undelivered"}`` so the caller can
       decide what to do (queue for retry, raise, log, etc.).

    This function never raises; delivery errors are logged at DEBUG/WARNING level.

    Returns:
        dict with at minimum ``{"status": str, "target": str}``.
        ``status`` is ``"delivered"`` on success or ``"undelivered"`` when no
        transport route is found.
    """
    # ── Tier 1: in-process asyncio queue ────────────────────────────────────
    try:
        from nucleus.Z_Spore.engine.message_transport import deliver  # noqa: PLC0415

        delivered = await deliver(target_id, frame)
        if delivered:
            _log.debug("A2A transport tier-1 (in-process queue) → %s", target_id)
            return {"status": "delivered", "tier": "in-process", "target": target_id}
    except Exception as exc:  # noqa: BLE001 — transport errors must never crash callers
        _log.debug("A2A tier-1 (in-process) failed for '%s': %s", target_id, exc)

    # ── Tier 2: HTTP transport ───────────────────────────────────────────────
    endpoint = lookup_endpoint(target_id)
    if endpoint:
        try:
            from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import (  # noqa: PLC0415
                HttpRPCRelay,
            )

            # Wrap the complete frame in the RPC params so the remote peer can
            # reconstruct the full JSON-RPC envelope.
            rpc_params = {"frame": frame}
            method = frame.get("method", "")
            result = await HttpRPCRelay.call_remote(endpoint, method, rpc_params)

            if result.get("status") != "error":
                _log.debug(
                    "A2A transport tier-2 (HTTP) → %s @ %s", target_id, endpoint
                )
                return {
                    "status": "delivered",
                    "tier": "http",
                    "target": target_id,
                    "endpoint": endpoint,
                    "remote_result": result,
                }
            else:
                _log.warning(
                    "A2A HTTP transport to '%s' failed: %s",
                    target_id,
                    result.get("message", "unknown error"),
                )
        except Exception as exc:  # noqa: BLE001
            _log.warning("A2A tier-2 (HTTP) failed for '%s': %s", target_id, exc)

    # ── Tier 3: undelivered ──────────────────────────────────────────────────
    _log.debug(
        "A2A transport: no delivery route for target '%s' — frame undelivered", target_id
    )
    return {"status": "undelivered", "target": target_id}
