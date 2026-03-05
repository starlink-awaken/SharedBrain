"""
Domain Decoupling Core Module

This module provides the core infrastructure for inter-domain communication:
- DomainBus: Pub/Sub and Request/Response communication
- DomainAPI: API gateway for domain boundaries
- DIContainer: Dependency injection container
- Security: Authentication and encryption for inter-domain communication
"""

from .domain_bus import DomainBus, Event, EventType, Response, Subscription
from .domain_api import DomainAPI, APISpec, APIEndpoint, APIParameter, APIMethod
from .di_container import DIContainer, Lifecycle
from .exceptions import DomainError, DomainNotFoundError, TimeoutError
from .models import DomainMessage, MessageType, MessagePriority
from .security import (
    DomainAuthenticator,
    DomainEncryptor,
    SecureDomainBus,
    AuthLevel,
    AuthToken,
    DomainCredentials,
    EncryptionMode,
    EncryptedMessage,
)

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
