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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Communication Protocols - 通讯协议"
---

Communication Protocols Module

提供Agent间通讯协议和RPC中继。
"""

# a2a_protocol.py is symlinked, import from actual location
try:
    from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol
except ImportError:
    try:
        from organs.D_Execution.organs.engine.a2a_protocol import A2AProtocol
    except ImportError:
        # Fallback: create a minimal stub
        class A2AProtocol:
            """Stub for missing A2AProtocol"""
            pass

# bos_agent_router_bridge is a module with functions, not a class
from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import HttpRPCRelay

# Backward compatibility alias
HTTPRPCRelay = HttpRPCRelay

__all__ = [
    "A2AProtocol",
    "HttpRPCRelay",
    "HTTPRPCRelay",  # Backward compatibility
    "bos_agent_router_bridge",
]
