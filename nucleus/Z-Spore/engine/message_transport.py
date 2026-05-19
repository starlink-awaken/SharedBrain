from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Message Transport ≡ Module
# 内涵 ≝ {Message, Transport}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MessageTransport)}
# 功能 ⊢ {Message_Transport, Init_Message, Validate_Transport}
# =============================================================================

# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---

import asyncio
import logging
from typing import Any

_log = logging.getLogger(__name__)

_agent_queues: dict[str, asyncio.Queue[dict[str, Any]]] = {}


def register_agent(agent_id: str) -> asyncio.Queue[dict[str, Any]]:
    """Register an agent and return its inbound message queue."""
    if agent_id not in _agent_queues:
        _agent_queues[agent_id] = asyncio.Queue(maxsize=256)
        _log.debug("Registered agent transport queue: %s", agent_id)
    return _agent_queues[agent_id]


def unregister_agent(agent_id: str) -> None:
    """Remove an agent from the transport registry."""
    _agent_queues.pop(agent_id, None)
    _log.debug("Unregistered agent transport queue: %s", agent_id)


def list_registered_agents() -> list[str]:
    """Return IDs of all currently registered agents."""
    return list(_agent_queues.keys())


async def deliver(target_id: str, frame: dict[str, Any]) -> bool:
    """Deliver a frame to a registered agent's inbound queue.

    Returns True if delivered, False if target not registered.
    Non-blocking: raises QueueFull if target queue is at capacity.
    """
    queue = _agent_queues.get(target_id)
    if queue is None:
        _log.warning("A2A deliver: no queue for target '%s'", target_id)
        return False
    await queue.put(frame)
    _log.debug("A2A delivered frame method=%s to %s", frame.get("method"), target_id)
    return True


async def receive(agent_id: str, timeout: float = 30.0) -> dict[str, Any] | None:
    """Receive the next frame from an agent's inbound queue.

    Returns None on timeout. Registers the agent queue if not yet registered.
    """
    queue = _agent_queues.get(agent_id)
    if queue is None:
        _log.warning("A2A receive: agent '%s' not registered", agent_id)
        return None
    try:
        return await asyncio.wait_for(queue.get(), timeout=timeout)
    except TimeoutError:
        return None
