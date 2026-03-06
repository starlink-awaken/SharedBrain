"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Shared exception types for B-OS interfaces"
---
"""


class BosError(Exception):
    """Base exception for all B-OS errors."""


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
    """Raised when a database transaction or query fails."""
