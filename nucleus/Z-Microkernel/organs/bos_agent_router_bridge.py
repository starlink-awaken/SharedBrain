from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Agent Router Bridge ≡ Router
# 内涵 ≝ {Bos, Agent, Router, Bridge}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosAgentRouterBridge)}
# 功能 ⊢ {Bos_Agent, Agent_Router, Router_Init}
# =============================================================================



"""
Re-export shim so that both of these import paths resolve to the same module:

  from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import …
  from Z_Microkernel.organs.bos_agent_router_bridge import …          (short path)

Canonical source: nucleus/Z-Microkernel/mesh/protocols/bos_agent_router_bridge.py
"""


# NOTE: do NOT import from nucleus.Z_Microkernel.organs here – that would
# re-trigger organs/__init__.py and recreate the circular import.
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
)
