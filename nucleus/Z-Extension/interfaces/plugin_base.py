from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Plugin Base ≡ Module
# 内涵 ≝ {Plugin, Base}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PluginBase)}
# 功能 ⊢ {Plugin_Base, Init_Plugin, Validate_Base}
# =============================================================================

"""
---
Type: PluginBase
Layer: L2
Domain: Z-Extension
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [plugin, base, extension, interface]
---

插件基类接口 - D-Extension Phase 3

定义所有BOS插件必须实现的基础接口
"""


from abc import ABC, abstractmethod
from typing import Any


class PluginBase(ABC):
    """所有BOS插件的基类

    插件必须实现以下方法才能被BOS加载和管理：
    - initialize: 插件初始化
    - shutdown: 插件关闭清理
    """

    @abstractmethod
    def initialize(self, config: dict[str, Any]) -> None:
        """使用配置初始化插件

        Args:
            config: 插件配置字典，来自bos.yaml或数据库

        Raises:
            PluginInitError: 初始化失败时抛出
        """
        ...

    @abstractmethod
    def shutdown(self) -> None:
        """干净地关闭插件

        释放所有资源，关闭连接，确保可以安全卸载
        """
        ...

    def get_metadata(self) -> dict[str, Any]:
        """获取插件元数据 (可选重写)

        Returns:
            包含插件信息的字典，如名称、版本、作者等
        """
        return {
            "name": self.__class__.__name__,
            "version": "0.1.0",
        }


class PluginInitError(Exception):
    """插件初始化错误"""
    pass
