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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: Production
Layer: Z-Microkernel
Summary: Utility functions and constants
---

Utility layer providing common functions and constants.
"""

from nucleus.Z_Microkernel.utilities.constants import (  # noqa: F401
    DEFAULT_ASYNC_TIMEOUT,
    DEFAULT_DB_TIMEOUT,
    DEFAULT_HTTP_TIMEOUT,
    FEATURE_ARENA_ENABLED,
    FEATURE_SWARM_ENABLED,
    FEATURE_SYMPHONY_ENABLED,
    ActionType,
    AgentRole,
    NodeState,
    ResourceType,
    TaskStatus,
    VisionStatus,
)
from nucleus.Z_Microkernel.utilities.logging_utils import get_logger, setup_logger  # noqa: F401
from nucleus.Z_Microkernel.utilities.output_reshaper import OutputReshaper
from nucleus.Z_Microkernel.utilities.sqlite_utils import (  # noqa: F401
    ConnectionContext,
    create_connection,
    create_connection_ro,
)
from nucleus.Z_Microkernel.utilities.thread_utils import (  # noqa: F401
    AsyncSafeMixin,
    ReadWriteLock,
    ThreadSafeMixin,
)

__all__ = [
    "OutputReshaper",
    # constants
    "ActionType",
    "AgentRole",
    "DEFAULT_ASYNC_TIMEOUT",
    "DEFAULT_DB_TIMEOUT",
    "DEFAULT_HTTP_TIMEOUT",
    "FEATURE_ARENA_ENABLED",
    "FEATURE_SWARM_ENABLED",
    "FEATURE_SYMPHONY_ENABLED",
    "NodeState",
    "ResourceType",
    "TaskStatus",
    "VisionStatus",
    # logging
    "get_logger",
    "setup_logger",
    # sqlite
    "ConnectionContext",
    "create_connection",
    "create_connection_ro",
    # thread
    "AsyncSafeMixin",
    "ReadWriteLock",
    "ThreadSafeMixin",
]
