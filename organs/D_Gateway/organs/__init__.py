"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Summary: D-Gateway organ components
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from .cross_node_extension_discovery import (
    get_cross_node_extension_discovery,
)
from .extension_git_integration import GitSource, get_extension_git_integration
from .mcp_protocol_handler import (
    MCPProtocolHandler,
    MCPRequest,
    MCPResourceManager,
    MCPResponse,
    MCPToolManager,
)
from .unified_protocol_adapter import ProtocolType, ProtocolVersion, UnifiedProtocolAdapter

try:
    from .extension_market_client import get_extension_market_client
except ModuleNotFoundError as exc:
    _EXTENSION_MARKET_IMPORT_ERROR = exc

    def get_extension_market_client(*args, **kwargs):
        raise ModuleNotFoundError(
            "extension_market_client requires optional gateway market dependencies"
        ) from _EXTENSION_MARKET_IMPORT_ERROR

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
