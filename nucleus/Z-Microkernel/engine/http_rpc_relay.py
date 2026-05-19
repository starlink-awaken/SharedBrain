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
# Http Rpc Relay ≡ Module
# 内涵 ≝ {Http, Rpc, Relay}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HttpRpcRelay)}
# 功能 ⊢ {Http_Rpc, Rpc_Relay, Relay_Init}
# =============================================================================

"""
---
Type: Engine
Status: Active
Layer: L2
Summary: HTTP RPC relay re-export from mesh.protocols for engine-level patching in tests.
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/mesh-law-v1.md
---
Re-exports HttpRPCRelay from mesh.protocols so that test patches on
nucleus.Z_Microkernel.engine.http_rpc_relay.HttpRPCRelay affect the same
class object used by URIRouter.
"""

from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import HttpRPCRelay  # noqa: F401

__all__ = ["HttpRPCRelay"]
