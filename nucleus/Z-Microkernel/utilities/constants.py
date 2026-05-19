from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/shared/constants.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Constants ≡ Module
# 内涵 ≝ {Constants}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Constants)}
# 功能 ⊢ {Init_Constants, Execute_Constants, Validate_Constants}
# =============================================================================


"""
Shared constants and enums for the B-OS system.
"""
from enum import StrEnum


class TaskStatus(StrEnum):
    """Task status constants."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class VisionStatus(StrEnum):
    """Vision processing status."""

    PENDING = "PENDING"
    DECOMPOSED = "DECOMPOSED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ResourceType(StrEnum):
    """Resource types for RBAC."""

    FILE = "file"
    MEMORY = "memory"
    WORKSPACE = "workspace"
    AUDIT = "audit"


class ActionType(StrEnum):
    """Action types for RBAC."""

    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"


class AgentRole(StrEnum):
    """Agent roles for RBAC."""

    ADMIN = "admin"
    DEVELOPER = "developer"
    REVIEWER = "reviewer"
    EXECUTOR = "executor"


class NodeState(StrEnum):
    """Swarm node states."""

    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    BUSY = "BUSY"
    IDLE = "IDLE"


# Feature flags
FEATURE_SWARM_ENABLED = True
FEATURE_ARENA_ENABLED = True
FEATURE_SYMPHONY_ENABLED = True

# Default timeouts (seconds)
DEFAULT_DB_TIMEOUT = 30
DEFAULT_HTTP_TIMEOUT = 60
DEFAULT_ASYNC_TIMEOUT = 300
