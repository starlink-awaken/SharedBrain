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
# Base Membrane ≡ Module
# 内涵 ≝ {Base, Membrane}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BaseMembrane)}
# 功能 ⊢ {Base_Membrane, Init_Base, Validate_Membrane}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---
"""
BaseMembrane Interface - B-OS器官基础膜层接口

This module provides the abstract interface for all B-OS organ membrane layers.
Implemented by nucleus.Z_Spore.init.base_membrane.BaseMembrane
"""


from abc import ABC, abstractmethod
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as _ConcreteBaseMembrane


class IBaseMembrane(ABC):
    """B-OS器官基础膜层接口

    所有B-OS器官的基础膜层，提供：
    - 生命周期管理（初始化/关闭）
    - 安全沙盒和访问控制
    - 能量计量和代谢跟踪
    - 元数据加载和解析
    - 注册中心通信
    """

    # Shared base state set by concrete implementations; exposed so
    # SessionSync can call super().__init__(metadata_path=...) through
    # the interface without knowing the concrete class.
    metadata_path: str
    organ_name: str
    organ_id: str

    def __init__(self, metadata_path: str = "unknown") -> None:
        """Base initialiser — concrete subclasses MUST call super().__init__()."""
        self.metadata_path = metadata_path
        self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
        self.organ_id = ""

    @abstractmethod
    def initialize(self) -> None:
        """初始化膜层和器官

        执行初始化流程：
        - 加载元数据
        - 注册到协调器
        - 初始化安全网关
        - 设置验证器和触发器
        """
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """关闭膜层和释放资源

        执行清理流程：
        - 注销注册
        - 关闭连接
        - 释放资源
        """
        pass

    @abstractmethod
    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        """验证访问权限

        Args:
            operation: 操作名称
            context: 操作上下文

        Returns:
            bool: 是否允许访问
        """
        pass

    @abstractmethod
    def get_metadata(self) -> dict[str, Any]:
        """获取器官元数据

        Returns:
            包含器官元数据的字典
        """
        pass

    @abstractmethod
    def get_registry_info(self) -> dict[str, Any]:
        """获取注册信息

        Returns:
            包含注册中心信息的字典
        """
        pass


# Stable facade for callers that need the concrete membrane implementation.
BaseMembrane = _ConcreteBaseMembrane
