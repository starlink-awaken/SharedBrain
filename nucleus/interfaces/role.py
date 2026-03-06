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
    """A discrete permission granted to a role."""

    name: str
    resource: str = "*"
    actions: list[str] = field(default_factory=lambda: ["read"])

    def __str__(self) -> str:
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
        """Return structured permissions for this role."""
        pass


@dataclass
class SoulSchema:
    """
    Schema for Soul configuration.
    Defines the identity, characteristics, and capabilities of a role.
    """

    identity: dict[str, str] = field(default_factory=dict)
    characteristics: dict[str, Any] = field(default_factory=dict)
    capabilities: list[str] = field(default_factory=list)
    version: str = "1.0.0"

    def __post_init__(self):
        # Default structures if missing
        if "dynamic_traits" not in self.characteristics:
            self.characteristics["dynamic_traits"] = {}
        if "constraints" not in self.characteristics:
            self.characteristics["constraints"] = []


class Role(IRole):
    """
    Concrete implementation of Role supporting Soul injection and dynamic features.
    """

    def __init__(self, soul_data: dict[str, Any]):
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

    @property
    def capabilities(self) -> list[str]:
        return self.soul.capabilities

    def update_trait(self, key: str, value: Any):
        """Update a dynamic trait in the role's characteristics."""
        self.soul.characteristics["dynamic_traits"][key] = value
