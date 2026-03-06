"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Summary: SharedBrain B-OS Core Interfaces Definition — public interface package
Authority: AGENTS.md
---

Public interface package for SharedBrain B-OS.

This package defines the abstract base classes (ABC) and shared data-types
for the system's core components.  D-Domains MUST implement these interfaces
and AVOID direct cross-domain dependencies.

Re-exported symbols
-------------------
- IOrgan, IWorker, IMemory, ISecurity  — core ABC contracts
- IRole, Role, SoulSchema, Permission  — role / soul system
- BosError, EntityNotFoundError, TransactionFailedError  — exception hierarchy
- IBlobProvider, IRelationalProvider   — storage abstractions
- ISynapseWorker, AgentCard, MessageEnvelope, Receipt  — synapse protocol
"""
# SharedBrain Core Interfaces
# D-Domains MUST implement these interfaces and AVOID direct cross-domain dependencies.

import logging
from abc import ABC, abstractmethod
from typing import Any

_log = logging.getLogger(__name__)


class IOrgan(ABC):
    """Base interface for all Organs"""

    @abstractmethod
    def initialize(self) -> None:
        """Initialize the organ"""
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Shutdown the organ"""
        pass


class IWorker(ABC):
    """Interface for Compute Workers (Body)"""

    @property
    @abstractmethod
    def worker_id(self) -> str:
        pass

    @abstractmethod
    def execute(self, task: dict[str, Any]) -> dict[str, Any]:
        pass


class IMemory(ABC):
    """Interface for Memory Systems"""

    @abstractmethod
    def store(self, key: str, value: Any, context: dict | None = None) -> bool:
        pass

    @abstractmethod
    def retrieve(self, query: str, context: dict | None = None) -> Any:
        pass


class ISecurity(ABC):
    """Interface for Security & Immunity"""

    @abstractmethod
    def check_permission(self, subject: Any, action: str, resource: str) -> bool:
        pass


# Role interfaces
# Exceptions — EntityNotFoundError, TransactionFailedError
from .exceptions import BosError as BosError  # noqa: E402
from .exceptions import EntityNotFoundError as EntityNotFoundError  # noqa: E402
from .exceptions import TransactionFailedError as TransactionFailedError  # noqa: E402
from .role import IRole as IRole  # noqa: E402
from .role import Permission as Permission  # noqa: E402
from .role import Role as Role  # noqa: E402
from .role import SoulSchema as SoulSchema  # noqa: E402

# Storage interfaces — IBlobProvider, IRelationalProvider
from .storage import IBlobProvider as IBlobProvider  # noqa: E402
from .storage import IRelationalProvider as IRelationalProvider  # noqa: E402

# Synapse interfaces — ISynapseWorker, AgentCard, MessageEnvelope, Receipt
from .synapse import AgentCard as AgentCard  # noqa: E402
from .synapse import ISynapseWorker as ISynapseWorker  # noqa: E402
from .synapse import MessageEnvelope as MessageEnvelope  # noqa: E402
from .synapse import Receipt as Receipt  # noqa: E402

__all__ = [
    # Core ABC contracts
    "IOrgan",
    "IWorker",
    "IMemory",
    "ISecurity",
    # Role / soul system
    "IRole",
    "Role",
    "SoulSchema",
    "Permission",
    # Exception hierarchy
    "BosError",
    "EntityNotFoundError",
    "TransactionFailedError",
    # Storage abstractions
    "IBlobProvider",
    "IRelationalProvider",
    # Synapse protocol
    "ISynapseWorker",
    "AgentCard",
    "MessageEnvelope",
    "Receipt",
]
