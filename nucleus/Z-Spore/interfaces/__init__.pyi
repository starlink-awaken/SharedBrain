"""Z-Spore interfaces package stub with package-level re-exports."""

from __future__ import annotations

from typing import Any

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

class IOrgan:
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...


class IWorker:
    @property
    def worker_id(self) -> str: ...
    def execute(self, task: dict[str, Any]) -> dict[str, Any]: ...


class IMemory:
    def store(self, key: str, value: Any, context: dict[str, Any] | None = None) -> bool: ...
    def retrieve(
        self,
        query: str,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | list[Any] | str | bytes | None: ...
    def delete(self, key: str, context: dict[str, Any] | None = None) -> bool: ...


class ISecurity:
    def check_permission(self, subject: str | int, action: str, resource: str) -> bool: ...


__all__ = [
    "IOrgan",
    "IWorker",
    "IMemory",
    "ISecurity",
    "ActionType",
    "IRole",
    "Role",
    "SoulSchema",
    "Permission",
    "BosError",
    "EntityNotFoundError",
    "TransactionFailedError",
    "ErrorCatalog",
    "ErrorDomain",
    "ErrorSeverity",
    "IBlobProvider",
    "IRelationalProvider",
    "ISynapseWorker",
    "AgentCard",
    "MessageEnvelope",
    "Receipt",
]
