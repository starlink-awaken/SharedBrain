"""
---
Type: Infrastructure
Status: DEPRECATED
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Shared utilities - Backward Compatibility Layer'
---

DEPRECATED: This module provides backward compatibility only.
New code should import from nucleus.Z_Microkernel.utilities.*
"""

# Backward compatibility imports
from nucleus.Z_Microkernel.utilities.constants import (
    ActionType,
    AgentRole,
    NodeState,
    ResourceType,
    TaskStatus,
    VisionStatus,
)
from nucleus.Z_Microkernel.utilities.logging_utils import get_logger, setup_logger
from nucleus.Z_Microkernel.utilities.sqlite_utils import ConnectionContext, create_connection, create_connection_ro
from nucleus.Z_Microkernel.utilities.thread_utils import *

# Keep router in place for now
from .router import LRUCache, Router, URIRouter

__all__ = [
    "create_connection",
    "create_connection_ro",
    "ConnectionContext",
    "setup_logger",
    "get_logger",
    "TaskStatus",
    "VisionStatus",
    "ResourceType",
    "ActionType",
    "AgentRole",
    "NodeState",
    "LRUCache",
    "URIRouter",
    "Router",
]
