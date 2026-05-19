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
# Federation ≡ Module
# 内涵 ≝ {Federation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Federation)}
# 功能 ⊢ {Init_Federation, Execute_Federation, Validate_Federation}
# =============================================================================

"""Mock two-node federation for integration tests.

Provides deterministic fake node identities and a lightweight handshake
simulation that exercises :class:`~organs.D_Gateway.organs.synapse_link.SynapseLink`
without requiring a real HTTP server.
"""


import base64
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Deterministic mock key material
# ---------------------------------------------------------------------------

_NODE_A_PRIVATE = base64.b64encode(b"\xaa" * 32).decode()
_NODE_A_PUBLIC = base64.b64encode(b"\xab" * 32).decode()
_NODE_B_PRIVATE = base64.b64encode(b"\xba" * 32).decode()
_NODE_B_PUBLIC = base64.b64encode(b"\xbb" * 32).decode()

_NODE_A_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
_NODE_B_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


@dataclass
class MockNodePair:
    """Two mock B-OS nodes that can handshake with each other."""

    node_a_id: str
    node_b_id: str
    node_a_key: str  # base64-encoded public key for node A
    node_b_key: str  # base64-encoded public key for node B


def make_mock_node_pair() -> MockNodePair:
    """Return two deterministic mock node identities.

    The identities are **not** generated at random — they are fixed across
    test runs so tests remain reproducible without mocking ``uuid.uuid4``.
    """
    return MockNodePair(
        node_a_id=_NODE_A_ID,
        node_b_id=_NODE_B_ID,
        node_a_key=_NODE_A_PUBLIC,
        node_b_key=_NODE_B_PUBLIC,
    )


async def simulate_handshake(pair: MockNodePair) -> tuple[bool, bool]:
    """Simulate a bidirectional handshake between two mock nodes.

    Calls :py:meth:`SynapseLink.handle_hello` on each side directly, without
    any network I/O.

    Returns:
        ``(a_registered_b, b_registered_a)`` — ``True`` when the corresponding
        node was auto-registered in the peer's registry.
    """
    # Import here to avoid module-level import issues in test collection.
    import tempfile  # noqa: PLC0415

    from organs.D_Gateway.organs.node_identity import NodeIdentityManager  # noqa: PLC0415
    from organs.D_Gateway.organs.synapse_link import SynapseLink  # noqa: PLC0415

    # Create real (but temporary) node identities so handle_hello can return
    # our own node_id/public_key in the response.
    with tempfile.TemporaryDirectory() as td:
        id_a = NodeIdentityManager(identity_path=f"{td}/id_a.json").load_or_create()
        id_b = NodeIdentityManager(identity_path=f"{td}/id_b.json").load_or_create()

    link_a = SynapseLink(local_identity=id_a)
    link_b = SynapseLink(local_identity=id_b)

    # Node B sends hello to A
    hello_from_b = {
        "node_id": pair.node_b_id,
        "public_key": pair.node_b_key,
        "display_name": "node-b",
    }
    link_a.handle_hello(hello_from_b)

    # Node A sends hello to B
    hello_from_a = {
        "node_id": pair.node_a_id,
        "public_key": pair.node_a_key,
        "display_name": "node-a",
    }
    link_b.handle_hello(hello_from_a)

    a_registered_b = link_a.get_node(pair.node_b_id) is not None
    b_registered_a = link_b.get_node(pair.node_a_id) is not None
    return a_registered_b, b_registered_a
