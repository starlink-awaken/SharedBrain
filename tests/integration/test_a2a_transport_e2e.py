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
# Test A2a Transport E2e ≡ Test
# 内涵 ≝ {Test, A2a, Transport, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestA2aTransportE2e)}
# 功能 ⊢ {Test_A2a, A2a_Transport, Transport_Init}
# =============================================================================

# ---
# domain: integration
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Spore.engine.message_transport import (
    deliver,
    receive,
    register_agent,
    unregister_agent,
)


@pytest.mark.asyncio
async def test_two_agents_can_exchange_messages():
    """End-to-end: agent A sends to agent B, agent B receives."""
    register_agent("agent_A")
    register_agent("agent_B")

    frame = {"jsonrpc": "2.0", "method": "test.ping", "params": {"msg": "hello"}, "id": 1}

    delivered = await deliver("agent_B", frame)
    assert delivered is True

    received = await receive("agent_B", timeout=1.0)
    assert received is not None
    assert received["method"] == "test.ping"
    assert received["params"]["msg"] == "hello"

    unregister_agent("agent_A")
    unregister_agent("agent_B")


@pytest.mark.asyncio
async def test_deliver_to_unregistered_agent_returns_false():
    """Delivering to unknown agent must return False, not raise."""
    result = await deliver("nonexistent_agent_xyz", {"method": "test"})
    assert result is False


@pytest.mark.asyncio
async def test_receive_timeout_returns_none():
    """Receive with no messages must return None after timeout."""
    register_agent("idle_agent")
    result = await receive("idle_agent", timeout=0.1)
    assert result is None
    unregister_agent("idle_agent")


@pytest.mark.asyncio
async def test_a2a_protocol_send_uses_transport():
    """A2AProtocol.send_request() must deliver via transport when target registered."""
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    register_agent("target_agent")

    protocol = A2AProtocol()
    result = await protocol.send_request("target_agent", "test.method", {"key": "val"})

    # Must report delivered (not return raw frame)
    assert isinstance(result, dict)
    # Target queue must have the frame
    msg = await receive("target_agent", timeout=1.0)
    assert msg is not None

    unregister_agent("target_agent")


@pytest.mark.asyncio
async def test_a2a_protocol_send_unregistered_target_returns_explicit_undelivered():
    """Awaited send_request must surface undelivered transport status for unknown targets."""
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol

    protocol = A2AProtocol()
    result = await protocol.send_request("missing_target_agent", "test.method", {"key": "val"})

    assert result["jsonrpc"] == "2.0"
    assert result["result"]["status"] == "undelivered"
    assert result["result"]["target"] == "missing_target_agent"
    assert "method" not in result
