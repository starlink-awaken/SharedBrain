"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Summary: Role and Soul Interfaces for B-OS
Authority: AGENTS.md
---
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

__all__ = ["IRole", "Role", "SoulSchema", "Permission"]

_log = logging.getLogger(__name__)


@dataclass
class Permission:
    """A discrete permission granted to a role.

    Attributes:
        name: Human-readable identifier for this permission (e.g. ``'read_data'``).
        resource: Target resource path or ``'*'`` to match any resource.
        actions: List of permitted operation names (e.g. ``['read', 'write']``).
    """

    name: str
    resource: str = "*"
    actions: list[str] = field(default_factory=lambda: ["read"])

    def __str__(self) -> str:
        """Return a compact string representation of this permission.

        Returns:
            str: Colon-separated string in the form
                ``'<name>:<resource>:<action1>,<action2>,...'``.
                Example: ``'read_data:storage/blobs:read'``.
        """
        return f"{self.name}:{self.resource}:{','.join(self.actions)}"


class IRole(ABC):
    """Interface for Roles (Soul)"""

    @property
    @abstractmethod
    def role_id(self) -> str:
        pass

    @property
    @abstractmethod
    def permissions(self) -> Any:
        pass

    @abstractmethod
    def get_permissions(self) -> list[Permission]:
        """Return all structured permissions held by this role.

        Returns:
            list[Permission]: All permissions currently assigned to this role.
                Returns an empty list when the role has no permissions.

        Raises:
            No exceptions — implementations must return an empty list rather
                than ``None`` or raise when no permissions exist.
        """


@dataclass
class SoulSchema:
    """Schema for Soul configuration.

    Defines the identity, characteristics, and capabilities of a role.

    Attributes:
        identity: Mapping of identity keys (e.g. ``'role_id'``, ``'name'``).
        characteristics: Arbitrary role traits; always contains
            ``'dynamic_traits'`` (dict) and ``'constraints'`` (list) after
            ``__post_init__``.
        capabilities: List of capability identifiers this soul supports.
        version: Soul configuration schema version string (default ``'1.0.0'``).
    """

    identity: dict[str, str] = field(default_factory=dict)
    characteristics: dict[str, Any] = field(default_factory=dict)
    capabilities: list[str] = field(default_factory=list)
    version: str = "1.0.0"

    def __post_init__(self) -> None:
        """Ensure required characteristic keys are present with default values."""
        if "dynamic_traits" not in self.characteristics:
            self.characteristics["dynamic_traits"] = {}
        if "constraints" not in self.characteristics:
            self.characteristics["constraints"] = []


class Role(IRole):
    """Concrete implementation of Role supporting Soul injection and dynamic features."""

    def __init__(self, soul_data: dict[str, Any]) -> None:
        """Initialise a Role instance from a Soul configuration dictionary.

        Args:
            soul_data: Dict containing role configuration.  Supported keys:

                - ``identity`` (dict[str, str]): Identity fields such as
                  ``{'role_id': 'conductor', 'name': 'Conductor'}``.
                - ``characteristics`` (dict[str, Any]): Trait configuration;
                  may contain ``'constraints'`` (permission list) and
                  ``'dynamic_traits'`` (mutable runtime traits).
                - ``capabilities`` (list[str]): Capability identifiers.
                - ``version`` (str): Soul schema version; defaults to ``'1.0.0'``.

                Missing keys are filled with :class:`SoulSchema` defaults
                and never raise exceptions.
        """
        self.soul = SoulSchema(
            identity=soul_data.get("identity", {}),
            characteristics=soul_data.get("characteristics", {}),
            capabilities=soul_data.get("capabilities", []),
            version=soul_data.get("version", "1.0.0"),
        )

    @property
    def role_id(self) -> str:
        return self.soul.identity.get("role_id", "unknown")

    @property
    def permissions(self) -> Any:
        # In a real implementation, this might link to a permission engine
        return self.soul.characteristics.get("constraints", [])

    def get_permissions(self) -> list[Permission]:
        """Return structured Permission objects derived from role constraints."""
        raw = self.soul.characteristics.get("constraints", [])
        result: list[Permission] = []
        for item in raw:
            try:
                if isinstance(item, Permission):
                    result.append(item)
                elif isinstance(item, str):
                    result.append(Permission(name=item))
                elif isinstance(item, dict):
                    result.append(Permission(**item))
                else:
                    _log.warning("Skipping malformed permission item: %r", item)
            except (TypeError, ValueError) as e:
                _log.warning("Failed to parse permission %r: %s", item, e)
        return result

    @staticmethod
    def _matches_resource(pattern: str, resource: str) -> bool:
        """Determine whether *pattern* matches *resource*.

        Supports exact matching and the single wildcard token ``'*'``,
        which matches any resource string.

        Args:
            pattern: The resource pattern stored in a :class:`Permission`;
                either a literal resource path or ``'*'``.
            resource: The concrete resource being requested.

        Returns:
            bool: ``True`` if *pattern* equals *resource* or *pattern* is
                ``'*'``; ``False`` otherwise.
        """
        return pattern in ("*", resource)

    def has_permission(self, resource: str, action: str) -> bool:
        """Check whether this role has permission to perform *action* on *resource*.

        Iterates over :meth:`get_permissions` and returns ``True`` as soon as a
        permission whose resource matches (exact or wildcard ``'*'``) and whose
        ``actions`` list contains *action* is found.

        Args:
            resource: Target resource path or name.  A permission with
                ``resource='*'`` matches any value.
            action: Operation name to check, e.g. ``'read'``, ``'write'``,
                ``'execute'``.

        Returns:
            bool: ``True`` if a matching :class:`Permission` exists;
                ``False`` otherwise.

        Raises:
            No exceptions — this method never raises.  If :meth:`get_permissions`
                raises internally (e.g. due to malformed data), the error is
                logged and ``False`` is returned.
        """
        try:
            for perm in self.get_permissions():
                if self._matches_resource(perm.resource, resource) and action in perm.actions:
                    return True
        except Exception as exc:  # pragma: no cover
            _log.warning("has_permission check failed for resource=%r action=%r: %s", resource, action, exc)
        return False

    @property
    def capabilities(self) -> list[str]:
        return self.soul.capabilities

    def update_trait(self, key: str, value: Any) -> None:
        """Update a dynamic trait in the role's characteristics.

        Args:
            key: Trait name to set or overwrite.
            value: New value for the trait.
        """
        self.soul.characteristics["dynamic_traits"][key] = value
