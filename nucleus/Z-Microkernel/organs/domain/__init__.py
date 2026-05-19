from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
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
import logging

"""
Domain Decoupling Core Module

This module provides the core infrastructure for inter-domain communication:
- DomainBus: Pub/Sub and Request/Response communication
- DomainAPI: API gateway for domain boundaries
- DIContainer: Dependency injection container
- Security: Authentication and encryption for inter-domain communication
"""

from .di_container import DIContainer, Lifecycle
from .domain_api import APIEndpoint, APIMethod, APIParameter, APISpec, DomainAPI
from .domain_bus import DomainBus, Event, EventType, Response, Subscription
from .exceptions import DomainError, DomainNotFoundError, TimeoutError
from .models import DomainMessage, MessagePriority, MessageType
from .security import (
    AuthLevel,
    AuthToken,
    DomainAuthenticator,
    DomainCredentials,
    DomainEncryptor,
    EncryptedMessage,
    EncryptionMode,
    SecureDomainBus,
)

_log = logging.getLogger(__name__)
__all__ = [
    # DomainBus
    "DomainBus",
    "Event",
    "EventType",
    "Response",
    "Subscription",
    # DomainAPI
    "DomainAPI",
    "APISpec",
    "APIEndpoint",
    "APIParameter",
    "APIMethod",
    # DIContainer
    "DIContainer",
    "Lifecycle",
    # Exceptions
    "DomainError",
    "DomainNotFoundError",
    "TimeoutError",
    # Models
    "DomainMessage",
    "MessageType",
    "MessagePriority",
    # Security
    "DomainAuthenticator",
    "DomainEncryptor",
    "SecureDomainBus",
    "AuthLevel",
    "AuthToken",
    "DomainCredentials",
    "EncryptionMode",
    "EncryptedMessage",
]
