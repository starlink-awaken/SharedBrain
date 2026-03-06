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
    BosError directly.
    """


class EntityNotFoundError(BosError):
    """Raised when a requested entity does not exist in storage.

    Used by IBlobProvider.read_blob() and IRelationalProvider.query_one()
    when the target resource cannot be located.
    """

    def __init__(self, entity_type: str = "", entity_id: str = "") -> None:
        self.entity_type = entity_type
        self.entity_id = entity_id
        msg = f"{entity_type} not found"
        if entity_id:
            msg += f": {entity_id}"
        super().__init__(msg)


class TransactionFailedError(BosError):
    """Raised when a database transaction or query fails.

    Raise this from IRelationalProvider implementations when a write operation,
    multi-statement transaction, or batch query cannot be committed.  Include
    the underlying database error message in the constructor for diagnostics.
    """
