from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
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
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Version: 1.0.0
Summary: SharedBrain B-OS Core Interfaces Definition — public interface package
Authority: nucleus/Z-Microkernel/AGENTS.md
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
- ErrorDomain, ErrorSeverity, ErrorCatalog — structured error system (TD-004)
- IBlobProvider, IRelationalProvider   — storage abstractions
- ISynapseWorker, AgentCard, MessageEnvelope, Receipt  — synapse protocol
"""


# SharedBrain Core Interfaces
# D-Domains MUST implement these interfaces and AVOID direct cross-domain dependencies.
import logging
from abc import ABC, abstractmethod
from typing import Any

# Sub-package re-exports — these imports are intentionally placed before the
# ABC class definitions to comply with PEP 8 / E402 import ordering.  No
# circular-dependency risk exists: none of the sub-packages import from this
# __init__ module.
from .exceptions import BosError as BosError
from .exceptions import EntityNotFoundError as EntityNotFoundError
from .exceptions import TransactionFailedError as TransactionFailedError
from .role import ActionType as ActionType
from .role import IRole as IRole
from .role import Permission as Permission
from .role import Role as Role
from .role import SoulSchema as SoulSchema
from .storage import IBlobProvider as IBlobProvider
from .storage import IRelationalProvider as IRelationalProvider
from .structured_error import ErrorCatalog as ErrorCatalog
from .structured_error import ErrorDomain as ErrorDomain
from .structured_error import ErrorSeverity as ErrorSeverity
from .synapse import AgentCard as AgentCard
from .synapse import ISynapseWorker as ISynapseWorker
from .synapse import MessageEnvelope as MessageEnvelope
from .synapse import Receipt as Receipt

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
    def retrieve(self, query: str, context: dict | None = None) -> dict | list | str | bytes | None:
        """Retrieve stored data matching *query*.

        Args:
            query: Key, search string, or semantic query used to locate the
                desired entry.  Interpretation is implementation-specific.
            context: Optional hint dict to narrow the search.  Recognised keys
                (implementations MAY honour additional keys):

                - ``'ttl'`` (``int``): Maximum age in seconds; entries older
                  than this value should be excluded from results.
                - ``'tags'`` (``list[str]``): Filter results to entries tagged
                  with *all* listed values.
                - ``'namespace'`` (``str``): Logical partition to search within
                  (e.g. ``'session'``, ``'global'``).
                - ``'top_k'`` (``int``): Return at most this many results for
                  semantic / vector queries.

        Returns:
            dict | list | str | bytes | None: The stored value, or ``None``
                if no matching entry is found.  The concrete type depends on
                what was originally passed to :meth:`store`.

        Raises:
            Exception: Implementation-specific errors on storage failures.
        """

    @abstractmethod
    def delete(self, key: str, context: dict | None = None) -> bool:
        """Remove the entry identified by *key* from the memory store.

        Args:
            key: The storage key previously used in :meth:`store`.
            context: Optional metadata dict to scope the deletion (e.g.
                ``{'namespace': 'session'}``).  Semantics are
                implementation-defined; unrecognised keys MUST be ignored.

        Returns:
            bool: ``True`` if the entry existed and was removed; ``False``
                if no entry with *key* was found (idempotent — does not
                raise on missing keys).

        Raises:
            Exception: Implementation-specific errors on unrecoverable
                storage failures (e.g. permission denied, I/O error).
        """


# ISecurity — permission-check contract for the B-OS immunity / access-control layer.
class ISecurity(ABC):
    """Abstract interface for security and immunity checks in B-OS."""

    @abstractmethod
    def check_permission(self, subject: str | int, action: str, resource: str) -> bool:
        """Determine whether *subject* is allowed to perform *action* on *resource*.

        Args:
            subject: The entity requesting access.  MUST be either a ``str``
                identifier (e.g. role name, user ID string, organ name) or an
                ``int`` numeric ID.  For richer principal objects use a
                string-keyed identifier extracted from the object before
                calling this method.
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


__all__ = [
    # Core ABC contracts
    "IOrgan",
    "IWorker",
    "IMemory",
    "ISecurity",
    # Role / soul system
    "ActionType",
    "IRole",
    "Role",
    "SoulSchema",
    "Permission",
    # Exception hierarchy
    "BosError",
    "EntityNotFoundError",
    "TransactionFailedError",
    # Structured error system (TD-004)
    "ErrorCatalog",
    "ErrorDomain",
    "ErrorSeverity",
    # Storage abstractions
    "IBlobProvider",
    "IRelationalProvider",
    # Synapse protocol
    "ISynapseWorker",
    "AgentCard",
    "MessageEnvelope",
    "Receipt",
]
