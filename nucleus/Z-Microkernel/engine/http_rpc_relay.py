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
