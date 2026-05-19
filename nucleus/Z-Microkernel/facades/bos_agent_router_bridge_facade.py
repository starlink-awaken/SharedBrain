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
# Bos Agent Router Bridge Facade ≡ Router
# 内涵 ≝ {Bos, Agent, Router, Bridge, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosAgentRouterBridgeFacade)}
# 功能 ⊢ {Bos_Agent, Agent_Router, Router_Init}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: BOS Agent Router Bridge facade for L2 organs
---

Provides a clean interface for Organs to access BOS Agent Router Bridge
without directly importing from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge.
"""


import logging
from typing import Any

logger = logging.getLogger(__name__)


def _get_bridge_module() -> Any:
    """Lazy load the actual bos_agent_router_bridge module."""
    try:
        from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
        return bos_agent_router_bridge
    except ImportError:
        logger.warning("bos_agent_router_bridge not available")
        return None


def agent_receive(target: str) -> list:
    """Receive messages for a target agent."""
    bridge = _get_bridge_module()
    if bridge is None:
        return []
    return bridge.agent_receive(target)


def agent_ack(msg_id: str) -> None:
    """Acknowledge a message."""
    bridge = _get_bridge_module()
    if bridge is None:
        return
    return bridge.agent_ack(msg_id)


def agent_send(
    source: str,
    target: str,
    phase: int,
    summary: str,
    content: str,
    constraints: str = "",
) -> str | None:
    """Send a message from source to target."""
    bridge = _get_bridge_module()
    if bridge is None:
        return None
    return bridge.agent_send(source, target, phase, summary, content, constraints)


def agent_send_envelope(envelope: Any) -> str | None:
    """Send an envelope message."""
    bridge = _get_bridge_module()
    if bridge is None:
        return None
    return bridge.agent_send_envelope(envelope)


def agent_receive_envelopes(target: str) -> list:
    """Receive envelope messages for a target."""
    bridge = _get_bridge_module()
    if bridge is None:
        return []
    return bridge.agent_receive_envelopes(target)


def register_node(node_id: str, role: str, node_type: str = "passive") -> None:
    """Register a node in the BOS network."""
    bridge = _get_bridge_module()
    if bridge is None:
        return
    return bridge.register_node(node_id, role, node_type)


def heartbeat(node_id: str) -> None:
    """Send heartbeat for a node."""
    bridge = _get_bridge_module()
    if bridge is None:
        return
    return bridge.heartbeat(node_id)


def get_online_nodes(timeout_seconds: int = 30) -> list:
    """Get list of online nodes."""
    bridge = _get_bridge_module()
    if bridge is None:
        return []
    return bridge.get_online_nodes(timeout_seconds)


def run_epilogue(worker_id: str, lessons_learned: str) -> bool:
    """Run epilogue for a worker."""
    bridge = _get_bridge_module()
    if bridge is None:
        return False
    return bridge.run_epilogue(worker_id, lessons_learned)


__all__ = [
    "agent_receive",
    "agent_ack",
    "agent_send",
    "agent_send_envelope",
    "agent_receive_envelopes",
    "register_node",
    "heartbeat",
    "get_online_nodes",
    "run_epilogue",
]
