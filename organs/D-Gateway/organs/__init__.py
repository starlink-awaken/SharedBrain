"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

from importlib import import_module

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""D-Gateway organs package."""
import logging

from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    NodeRecord,
    _metrics,
    _RequestTrace,
)
from organs.D_Gateway.organs.redis_message_queue import RedisMessageQueue

_log = logging.getLogger(__name__)

_EXTENSION_PUBLIC_API = {
    "get_extension_market_client": (
        "organs.D_Gateway.organs.extension_market_client",
        "get_extension_market_client",
    ),
    "get_extension_git_integration": (
        "organs.D_Gateway.organs.extension_git_integration",
        "get_extension_git_integration",
    ),
    "get_cross_node_extension_discovery": (
        "organs.D_Gateway.organs.cross_node_extension_discovery",
        "get_cross_node_extension_discovery",
    ),
    "GitSource": (
        "organs.D_Gateway.organs.extension_git_integration",
        "GitSource",
    ),
}


def __getattr__(name: str):
    """Expose stable extension seams lazily as part of the package public API."""
    export = _EXTENSION_PUBLIC_API.get(name)
    if export is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, attr_name = export
    value = getattr(import_module(module_name), attr_name)
    globals()[name] = value
    return value

__all__ = [
    "FederationRouter",
    "NodeRecord",
    "RedisMessageQueue",
    "GitSource",
    "_RequestTrace",
    "_metrics",
    "get_cross_node_extension_discovery",
    "get_extension_git_integration",
    "get_extension_market_client",
]
