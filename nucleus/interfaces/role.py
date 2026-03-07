"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: Role and Soul Interfaces for B-OS
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---
"""
from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

__all__ = ["ActionType", "IRole", "Role", "SoulSchema", "Permission"]


class ActionType(str, Enum):
    """Standard action types for B-OS permissions.

    Using ``str`` as a mixin means ``ActionType.READ == 'read'`` is ``True``,
    preserving full backward-compatibility with existing ``list[str]`` code.
    """

    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    ADMIN = "admin"
    WILDCARD = "*"

_log = logging.getLogger(__name__)


@dataclass
class Permission:
    """A discrete permission granted to a role.

    Attributes:
        name: Human-readable identifier for this permission (e.g. ``'read_data'``).
        resource: Target resource path or ``'*'`` to match any resource.
        actions: List of permitted operation names (e.g. ``['read', 'write']``).
        expires_at: Optional UNIX timestamp (seconds since epoch) after which this
            permission is no longer valid.  ``None`` means the permission never
            expires.  Use ``time.time()`` to obtain the current timestamp.
    """

    name: str
    resource: str = "*"
    actions: list[str] = field(default_factory=lambda: [ActionType.READ])
    expires_at: float | None = None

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
        schema_version: Integer schema revision used for future migrations
            (default ``1``).  Increment when the serialised format changes in a
            backwards-incompatible way.
    """

    identity: dict[str, str] = field(default_factory=dict)
    characteristics: dict[str, Any] = field(default_factory=dict)
    capabilities: list[str] = field(default_factory=list)
    version: str = "1.0.0"
    schema_version: int = 1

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
        self._perm_cache: list[Permission] | None = None

    @property
    def role_id(self) -> str:
        return self.soul.identity.get("role_id", "unknown")

    @property
    def permissions(self) -> Any:
        # In a real implementation, this might link to a permission engine
        return self.soul.characteristics.get("constraints", [])

    def get_permissions(self, **kwargs: Any) -> list[Permission]:
        """Return structured Permission objects derived from role constraints.

        Results are cached after the first call.  Call
        :meth:`invalidate_permissions_cache` when ``soul.characteristics``
        changes to force a re-parse on the next call.

        .. deprecated:: *strict* kwarg
            The ``strict`` keyword argument is no longer supported and is
            silently ignored.  Malformed permission entries are always skipped
            with a warning log (the former ``strict=False`` behaviour).

        Returns:
            list[Permission]: Parsed permissions; empty list when none exist.
        """
        if kwargs.get("strict"):
            _log.warning(
                "get_permissions(strict=True) is deprecated and has no effect; "
                "malformed entries are always skipped with a warning."
            )
        if self._perm_cache is not None:
            return self._perm_cache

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
            except (TypeError, ValueError, KeyError) as e:
                _log.warning("Skipping malformed permission %r: %s", item, e)
        self._perm_cache = result
        return self._perm_cache

    def invalidate_permissions_cache(self) -> None:
        """Invalidate the cached permissions list.

        Call this whenever ``soul.characteristics`` (specifically the
        ``'constraints'`` key) is mutated so that the next call to
        :meth:`get_permissions` re-parses the updated data.
        """
        self._perm_cache = None

    @staticmethod
    def _matches_resource(pattern: str, resource: str) -> bool:
        """Determine whether *pattern* matches *resource*.

        Supports the following matching modes:

        - **Exact match**: ``pattern == resource``.
        - **Full wildcard** ``'*'`` or ``'**'``: matches *any* resource string.
        - **Single-segment wildcard** ``'prefix/*'``: matches any resource
          whose prefix equals *prefix* and whose suffix contains no ``'/'``
          (i.e. exactly one more path segment).
        - **Multi-segment wildcard** ``'prefix/**'``: matches any resource
          whose path starts with ``'prefix/'`` (any number of additional
          segments).

        Args:
            pattern: The resource pattern stored in a :class:`Permission`;
                either a literal path, ``'*'``, ``'**'``, or a path ending
                with ``'/*'`` or ``'/**'``.
            resource: The concrete resource being requested.

        Returns:
            bool: ``True`` if *pattern* matches *resource*; ``False``
                otherwise, including when either argument is not a string.
        """
        if not isinstance(resource, str) or not isinstance(pattern, str):
            return False
        if pattern in ("*", "**"):
            return True
        if pattern == resource:
            return True
        # Multi-segment wildcard: "storage/**" matches "storage/blobs/file"
        if pattern.endswith("/**"):
            prefix = pattern[:-3]
            return resource == prefix or resource.startswith(prefix + "/")
        # Single-segment wildcard: "storage/*" matches "storage/blobs" but not "storage/blobs/x"
        if pattern.endswith("/*"):
            prefix = pattern[:-2]
            if resource.startswith(prefix + "/"):
                tail = resource[len(prefix) + 1 :]
                return "/" not in tail
        return False

    def has_permission(self, resource: str, action: str) -> bool:
        """Check whether this role has permission to perform *action* on *resource*.

        Iterates over :meth:`get_permissions` and returns ``True`` as soon as a
        non-expired permission whose resource matches and whose ``actions`` list
        contains *action* is found.

        **Wildcard semantics for** :attr:`Permission.resource`:

        - ``"*"`` or ``"**"`` — matches *any* resource (full wildcard).
        - ``"prefix/*"`` — matches exactly one additional path segment after
          ``prefix/`` (e.g. ``"storage/*"`` matches ``"storage/blobs"`` but
          **not** ``"storage/blobs/file"``).
        - ``"prefix/**"`` — matches *any* number of additional segments after
          ``prefix/`` (e.g. ``"storage/**"`` matches both ``"storage/blobs"``
          and ``"storage/blobs/file"``).
        - Exact string — matches only that literal resource path.

        **Expiry**: A :class:`Permission` whose ``expires_at`` field is set and
        whose expiry timestamp is in the past (``time.time() > expires_at``) is
        silently skipped and never grants access.

        Args:
            resource: Target resource path or name.
            action: Operation name to check, e.g. ``'read'``, ``'write'``,
                ``'execute'``.

        Returns:
            bool: ``True`` if a matching, non-expired :class:`Permission`
                exists; ``False`` otherwise.

        Raises:
            No exceptions — this method never raises.  If :meth:`get_permissions`
                raises internally (e.g. due to malformed data), the error is
                logged and ``False`` is returned.
        """
        try:
            now = time.time()
            for perm in self.get_permissions():
                if perm.expires_at is not None and now > perm.expires_at:
                    continue
                if self._matches_resource(perm.resource, resource) and action in perm.actions:
                    return True
        except (TypeError, ValueError, AttributeError) as exc:  # pragma: no cover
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
