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


# IOrgan — lifecycle contract for all pluggable organs (init/shutdown hooks).
class IOrgan(ABC):
    """Base lifecycle interface for all Organs in the B-OS organ registry."""

    @abstractmethod
    def initialize(self) -> None:
        """Bootstrap the organ and allocate any required resources.

        Called once by the organ registry before the organ receives any
        messages or tasks.  Implementations should be idempotent — calling
        ``initialize()`` on an already-initialised organ must not raise.

        Returns:
            None

        Raises:
            Exception: Any subclass may raise on unrecoverable startup
                failures; callers should treat this as fatal for the organ.
        """

    @abstractmethod
    def shutdown(self) -> None:
        """Gracefully release all resources held by this organ.

        Called by the organ registry during controlled shutdown sequences.
        Implementations should flush pending work and close connections before
        returning.  Must not raise; log errors instead.

        Returns:
            None
        """


# IWorker — compute unit contract; receives typed task dicts and returns results.
class IWorker(ABC):
    """Abstract interface for compute workers in the B-OS body layer."""

    @property
    @abstractmethod
    def worker_id(self) -> str:
        """Stable, unique identifier for this worker instance.

        Returns:
            str: Non-empty identifier string used for routing and logging.
        """

    @abstractmethod
    def execute(self, task: dict[str, Any]) -> dict[str, Any]:
        """Execute a task payload and return a structured result.

        Args:
            task: Arbitrary dict describing the work to perform.  The
                expected schema is worker-specific; see the concrete
                implementation for required and optional keys.

        Returns:
            dict[str, Any]: Result dict.  Must always contain at least
                ``'status'`` (``'ok'`` | ``'error'``) and ``'worker_id'``
                matching :attr:`worker_id`.  Additional keys are
                implementation-defined.

        Raises:
            NotImplementedError: If not overridden.
            Exception: Worker-specific errors on unrecoverable task failures;
                callers should handle these defensively.
        """


# IMemory — key/query storage abstraction; supports structured and semantic retrieval.
class IMemory(ABC):
    """Abstract interface for memory systems (short-term, long-term, vector stores)."""

    @abstractmethod
    def store(self, key: str, value: Any, context: dict | None = None) -> bool:
        """Persist *value* under *key* with optional metadata context.

        Args:
            key: Unique storage key for later retrieval.
            value: The data to store; may be any serialisable type.
            context: Optional metadata dict attached to the entry
                (e.g. ``{'ttl': 3600, 'tags': ['session']}``).

        Returns:
            bool: ``True`` on success; ``False`` if the store operation failed
                without raising (e.g. capacity exceeded).

        Raises:
            Exception: Implementation-specific errors on unrecoverable failures.
        """

    @abstractmethod
    def retrieve(
        self, query: str, context: dict | None = None
    ) -> dict | list | str | bytes | None:
        """Retrieve stored data matching *query*.

        Args:
            query: Key, search string, or semantic query used to locate the
                desired entry.  Interpretation is implementation-specific.
            context: Optional hint dict to narrow the search (e.g.
                ``{'namespace': 'session', 'top_k': 5}``).

        Returns:
            dict | list | str | bytes | None: The stored value, or ``None``
                if no matching entry is found.  The concrete type depends on
                what was originally passed to :meth:`store`.

        Raises:
            Exception: Implementation-specific errors on storage failures.
        """


# ISecurity — permission-check contract for the B-OS immunity / access-control layer.
class ISecurity(ABC):
    """Abstract interface for security and immunity checks in B-OS."""

    @abstractmethod
    def check_permission(self, subject: Any, action: str, resource: str) -> bool:
        """Determine whether *subject* is allowed to perform *action* on *resource*.

        Args:
            subject: The entity (user, role, organ, worker) requesting access.
                May be a string identifier, a :class:`~nucleus.interfaces.Role`
                instance, or any domain-specific principal object.
            action: The operation being requested (e.g. ``'read'``,
                ``'write'``, ``'execute'``).
            resource: The target resource path or name (e.g.
                ``'storage/blobs/my-file'``).

        Returns:
            bool: ``True`` if access is granted; ``False`` if denied.

        Raises:
            No exceptions — implementations must return ``False`` on internal
                errors rather than propagating them to callers.
        """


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
