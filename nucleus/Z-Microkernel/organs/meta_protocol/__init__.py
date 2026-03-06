"""
---
Type: Service
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Meta-Protocol cognitive enhancement service - provides reflexive thinking capabilities to all organs"
---

Meta-Protocol Engine Package

This package provides cognitive enhancement capabilities as a Z-Microkernel layer service.
All domain organs can use these operations to enhance their decision-making processes.

Core exports:
- MetaProtocolService: Singleton service providing 7 cognitive operations
- CognitiveResult: Result structure for all cognitive operations
- TransparencyAnnotation: Transparency metadata for decisions
"""

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    TransparencyAnnotation,
    UncertaintyInterval,
)

# Service will be imported on-demand to avoid circular dependencies
__all__ = [
    "CognitiveResult",
    "TransparencyAnnotation",
    "Assumption",
    "UncertaintyInterval",
]


def get_service():
    """Get the MetaProtocolService singleton instance.

    This function provides lazy loading to avoid circular dependencies.

    Returns:
        MetaProtocolService: The singleton service instance
    """
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService
    return MetaProtocolService.get_instance()
