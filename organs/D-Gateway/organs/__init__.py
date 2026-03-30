"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Summary: D-Gateway organ components
---
"""

from .unified_protocol_adapter import UnifiedProtocolAdapter, ProtocolType, ProtocolVersion
from .mcp_protocol_handler import (
    MCPProtocolHandler,
    MCPRequest,
    MCPResponse,
    MCPResourceManager,
    MCPToolManager,
)
from .cross_node_extension_discovery import (
    get_cross_node_extension_discovery,
)
from .extension_git_integration import GitSource, get_extension_git_integration
from .extension_market_client import get_extension_market_client

__all__ = [
    "UnifiedProtocolAdapter",
    "ProtocolType",
    "ProtocolVersion",
    "MCPProtocolHandler",
    "MCPRequest",
    "MCPResponse",
    "MCPResourceManager",
    "MCPToolManager",
    "get_extension_market_client",
    "get_extension_git_integration",
    "get_cross_node_extension_discovery",
    "GitSource",
]
