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
# Exceptions ≡ Module
# 内涵 ≝ {Exceptions}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Exceptions)}
# 功能 ⊢ {Init_Exceptions, Execute_Exceptions, Validate_Exceptions}
# =============================================================================

"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Version: 1.0.0
Summary: Shared exception types for B-OS interfaces
Owner: '@Kiro'
Authority: nucleus/Z-Microkernel/AGENTS.md
---

Shared exception hierarchy for the SharedBrain B-OS runtime.
All domain code should catch BosError rather than bare Exception where possible.

Error codes follow format: DOMAIN_NOUN_VERB, e.g. DB_RECORD_NOT_FOUND.
Built-in defaults: 'NOT_FOUND' for EntityNotFoundError,
'TRANSACTION_FAILED' for TransactionFailedError.
"""


__all__ = [
    "BosError",
    "EntityNotFoundError",
    "TransactionFailedError",
    "ContractViolationError",
    "PermissionDeniedError",
]

from typing import Any


class BosError(Exception):
    """Base exception for all B-OS errors.

    Subclass this for any domain-specific error that should be catchable
    by generic B-OS error handlers.  Prefer specific subclasses over raising
    :class:`BosError` directly.

    Args:
        message: Human-readable description of the error.
        code: Optional machine-readable error code (e.g. ``'E001'``,
            ``'NOT_FOUND'``).  ``None`` when not applicable.
        context: Optional dict of additional diagnostic key/value pairs
            (e.g. ``{'entity_id': 'abc', 'operation': 'read'}``).
            A shallow copy is taken to prevent external mutation.
            Defaults to an empty dict when not supplied.

    Attributes:
        code (str | None): Machine-readable error code, or ``None``.
        context (dict[str, Any]): Diagnostic context dict; never ``None``;
            isolated from the caller's original dict.

    Raises:
        No exceptions — constructor is always safe to call.
    """

    def __init__(
        self,
        message: str,
        code: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.context: dict[str, Any] = dict(context) if context else {}

    def __repr__(self) -> str:
        """Return an unambiguous developer-friendly representation.

        Returns:
            str: String in the form
                ``'ClassName(message=<msg>, code=<code>)'`` or
                ``'ClassName(message=<msg>, code=<code>, context=<ctx>)'``
                when non-empty context is present.
                Example: ``"BosError(message='disk full', code='E500', context={'path': '/tmp'})"``
        """
        ctx_str = f", context={self.context!r}" if self.context else ""
        return f"{type(self).__name__}(message={str(self)!r}, code={self.code!r}{ctx_str})"

    def __eq__(self, other: object) -> bool:
        """Compare two :class:`BosError` instances by ``code`` and ``message``.

        Two errors are considered equal when they have the same ``code`` and
        the same string message, regardless of runtime type or ``context``.

        Args:
            other: Object to compare against.

        Returns:
            bool: ``True`` if *other* is a :class:`BosError` with matching
                ``code`` and ``message``; ``False`` otherwise.
        """
        return isinstance(other, BosError) and self.code == other.code and str(self) == str(other)


class EntityNotFoundError(BosError):
    """Raised when a requested entity does not exist in storage.

    Used by ``IBlobProvider.read_blob()`` and ``IRelationalProvider.query_one()``
    when the target resource cannot be located.

    Args:
        entity_type: The type name of the missing entity (e.g. ``'User'``).
            Defaults to ``'unknown'`` when the caller does not know or cannot
            determine the entity type.
        entity_id: The identifier that was searched for; optional.
        code: Optional machine-readable error code; defaults to ``'NOT_FOUND'``.
        context: Optional diagnostic context dict passed to :class:`BosError`.
    """

    def __init__(
        self,
        entity_type: str = "unknown",
        entity_id: str = "",
        code: str | None = "NOT_FOUND",
        context: dict[str, Any] | None = None,
    ) -> None:
        self.entity_type = entity_type
        self.entity_id = entity_id
        msg = f"{entity_type} not found"
        if entity_id:
            msg += f": {entity_id}"
        super().__init__(msg, code=code, context=context)


class TransactionFailedError(BosError):
    """Raised when a database transaction or query fails.

    Raise this from ``IRelationalProvider`` implementations when a write
    operation, multi-statement transaction, or batch query cannot be
    committed.  Include the underlying database error message for diagnostics.

    Args:
        message: Human-readable description of the failure.
        operation: Optional name of the operation that failed
            (e.g. ``'INSERT'``, ``'commit'``).  This is a convenience
            shorthand automatically stored under ``context['operation']``;
            for full diagnostic context use ``self.context`` directly.
        code: Optional machine-readable error code; defaults to
            ``'TRANSACTION_FAILED'``.
        context: Optional diagnostic context dict passed to :class:`BosError`.

    Attributes:
        operation (str | None): The operation that triggered the failure.
            Also available via ``self.context['operation']`` when set.
    """

    def __init__(
        self,
        message: str = "",
        operation: str | None = None,
        code: str | None = "TRANSACTION_FAILED",
        context: dict[str, Any] | None = None,
    ) -> None:
        self.operation = operation
        ctx = dict(context or {})
        if operation:
            ctx.setdefault("operation", operation)
        super().__init__(message, code=code, context=ctx)


class ContractViolationError(TypeError):
    """Raised when a class fails to implement a required interface contract.

    Args:
        cls_name: Name of the class that violates the contract.
        missing_methods: List of method names the class did not implement.

    Attributes:
        cls_name (str): The violating class name.
        missing_methods (list): Methods that were not implemented.

    Raises:
        No exceptions — constructor is always safe to call.
    """

    def __init__(self, cls_name: str, missing_methods: list[str]) -> None:
        self.cls_name = cls_name
        self.missing_methods = missing_methods
        super().__init__(f"{cls_name} violates interface contract. Missing: {missing_methods}")


class PermissionDeniedError(PermissionError):
    """Raised when an operation is denied due to insufficient permissions.

    Args:
        agent_id: Identifier of the agent whose request was denied.
        operation: The operation that was not allowed.

    Raises:
        No exceptions — constructor is always safe to call.
    """

    def __init__(self, agent_id: str, operation: str) -> None:
        self.agent_id = agent_id
        self.operation = operation
        super().__init__(f"Agent '{agent_id}' denied permission for: {operation}")
