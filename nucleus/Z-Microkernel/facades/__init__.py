"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Facade layer for Z-Microkernel to Z-Spore access
---

Facade modules provide clean interfaces for Organs (L2) to access
Z-Spore (L0) and Z-Microkernel (L1) functionality without
direct imports that violate layer boundaries.
"""

from .path_resolver_facade import PathResolverFacade, get_path_resolver

__all__ = [
    "PathResolverFacade",
    "get_path_resolver",
]
