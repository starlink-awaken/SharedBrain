"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Summary: Shared exception types for B-OS interfaces
Authority: AGENTS.md
---

Shared exception hierarchy for the SharedBrain B-OS runtime.
All domain code should catch BosError rather than bare Exception where possible.
"""

__all__ = ["BosError", "EntityNotFoundError", "TransactionFailedError"]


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
            Defaults to an empty dict when not supplied.

    Attributes:
        code (str | None): Machine-readable error code, or ``None``.
        context (dict): Diagnostic context dict; never ``None``.

    Raises:
        No exceptions — constructor is always safe to call.
    """

    def __init__(
        self,
        message: str,
        code: str | None = None,
        context: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.context: dict = context or {}

    def __repr__(self) -> str:
        """Return an unambiguous developer-friendly representation.

        Returns:
            str: String in the form
                ``'ClassName(message=<msg>, code=<code>)'``.
                Example: ``"BosError(message='disk full', code='E500')"``
        """
        return f"{type(self).__name__}(message={str(self)!r}, code={self.code!r})"


class EntityNotFoundError(BosError):
    """Raised when a requested entity does not exist in storage.

    Used by ``IBlobProvider.read_blob()`` and ``IRelationalProvider.query_one()``
    when the target resource cannot be located.

    Args:
        entity_type: The type name of the missing entity (e.g. ``'User'``).
        entity_id: The identifier that was searched for; optional.
        code: Optional machine-readable error code; defaults to ``'NOT_FOUND'``.
        context: Optional diagnostic context dict passed to :class:`BosError`.
    """

    def __init__(
        self,
        entity_type: str = "",
        entity_id: str = "",
        code: str | None = "NOT_FOUND",
        context: dict | None = None,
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
            (e.g. ``'INSERT'``, ``'commit'``).
        code: Optional machine-readable error code; defaults to
            ``'TRANSACTION_FAILED'``.
        context: Optional diagnostic context dict passed to :class:`BosError`.

    Attributes:
        operation (str | None): The operation that triggered the failure.
    """

    def __init__(
        self,
        message: str = "",
        operation: str | None = None,
        code: str | None = "TRANSACTION_FAILED",
        context: dict | None = None,
    ) -> None:
        self.operation = operation
        ctx = dict(context or {})
        if operation:
            ctx.setdefault("operation", operation)
        super().__init__(message, code=code, context=ctx)
