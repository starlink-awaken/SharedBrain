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
        """返回该角色所持有的所有结构化权限列表。

        Returns:
            list[Permission]: 当前角色的权限列表；若角色无任何权限则返回空列表。

        Raises:
            无 — 实现方不应抛出异常；无权限时应返回空列表而非 None。
        """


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

    def __init__(self, soul_data: dict[str, Any]) -> None:
        """从 Soul 配置字典初始化 Role 实例。

        Args:
            soul_data: 包含角色配置的字典，支持以下键：

                - ``identity`` (dict[str, str]): 身份信息，例如
                  ``{"role_id": "conductor", "name": "Conductor"}``。
                - ``characteristics`` (dict[str, Any]): 特性配置，
                  可包含 ``constraints``（权限列表）和
                  ``dynamic_traits``（运行时可变特性）。
                - ``capabilities`` (list[str]): 该角色具备的能力标识列表。
                - ``version`` (str): Soul 配置版本号，默认 ``'1.0.0'``。

                缺失的键将使用 :class:`SoulSchema` 默认值填充，不会抛出异常。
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

    def has_permission(self, resource: str, action: str) -> bool:
        """检查该角色是否具有对指定资源执行指定操作的权限。

        遍历 :meth:`get_permissions` 返回的权限列表，若存在资源匹配
        （精确匹配或通配符 ``'*'``）且 ``action`` 在该权限的 actions
        列表中，则返回 ``True``。

        Args:
            resource: 目标资源路径或名称（支持通配符 ``'*'`` 匹配任意资源）。
            action: 操作名称，例如 ``'read'``、``'write'``、``'execute'``。

        Returns:
            True 若角色持有匹配的 :class:`Permission`；否则 False。
        """
        for perm in self.get_permissions():
            resource_match = perm.resource in ("*", resource)
            if resource_match and action in perm.actions:
                return True
        return False

    @property
    def capabilities(self) -> list[str]:
        return self.soul.capabilities

    def update_trait(self, key: str, value: Any):
        """Update a dynamic trait in the role's characteristics."""
        self.soul.characteristics["dynamic_traits"][key] = value
