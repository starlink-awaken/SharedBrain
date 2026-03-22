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

__all__ = [
    "FederationRouter",
    "NodeRecord",
    "RedisMessageQueue",
    "_RequestTrace",
    "_metrics",
]
