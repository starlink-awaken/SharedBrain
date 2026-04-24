"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Node Registry facade for L2 organs
---
"""

from __future__ import annotations
import logging
from typing import Any, ClassVar

logger = logging.getLogger(__name__)

class NodeRegistryFacade:
    """Facade for Node Registry services.
    
    Provides access to the mesh node registry without direct L1 internal imports.
    """
    _instance: ClassVar[NodeRegistryFacade | None] = None

    def __new__(cls) -> NodeRegistryFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_registry(self) -> Any:
        """Lazy load and return the NodeRegistry instance."""
        try:
            from nucleus.Z_Microkernel.mesh.discovery.node_registry import get_node_registry
            return get_node_registry()
        except ImportError as e:
            logger.error("Failed to load NodeRegistry: %s", e)
            return None

def get_node_registry_facade() -> NodeRegistryFacade:
    """Get the NodeRegistryFacade singleton."""
    return NodeRegistryFacade()
