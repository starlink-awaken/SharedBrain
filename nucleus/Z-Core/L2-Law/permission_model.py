# ---
# domain: Z-Core
# layer: law
# status: active
# ---
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class PermissionAction(Enum):
    """Canonical set of permission actions recognised by the law layer."""

    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    ADMIN = "admin"


@dataclass
class PermissionRule:
    """A single permission entry binding a role to a resource pattern."""

    role: str
    resource_pattern: str
    actions: list[PermissionAction]
    effect: str = "allow"  # "allow" | "deny"


@dataclass
class RoleDefinition:
    """Definition of a role and its associated permissions."""

    role_id: str
    name: str
    permissions: list[PermissionRule]
    parent_role: str | None = None  # inheritance


class IPermissionChecker(ABC):
    """Abstract interface for permission checking.

    Any RBAC / ABAC implementation MUST implement this contract so
    that the microkernel can enforce access control uniformly.
    """

    @abstractmethod
    def check(
        self, role: str, resource: str, action: PermissionAction
    ) -> bool:
        """Return True if the given role may perform *action* on *resource*."""
        ...

    @abstractmethod
    def list_roles(self) -> list[RoleDefinition]:
        """Return all known role definitions."""
        ...
