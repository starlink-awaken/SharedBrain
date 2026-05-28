"""

---

Type: Bridge

Status: ACTIVE

Version: 1.1.0

Owner: '@Prime'

Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md

Layer: L2

Constraint: "[!!] BOS_AGENT_ROUTER_BRIDGE"

Summary: 'Z-Spore compatibility shim for the canonical BOS Agent Router bridge'

Tags:

- bridge

- mcp

- agent-router

- messaging

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================


"""
Re-export shim so that legacy imports continue to resolve:

  from nucleus.Z_Spore.engine.bos_agent_router_bridge import …

Canonical source:
  nucleus/Z-Microkernel/mesh/protocols/bos_agent_router_bridge.py
"""

from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import *  # noqa: F401, F403
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (  # noqa: F401
    agent_ack,
    agent_receive,
    agent_receive_envelopes,
    agent_send,
    agent_send_envelope,
    get_online_nodes,
    heartbeat,
    register_node,
    run_epilogue,
)
