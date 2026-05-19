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
# Extension Interface ≡ Module
# 内涵 ≝ {Extension, Interface}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ExtensionInterface)}
# 功能 ⊢ {Extension_Interface, Init_Extension, Validate_Interface}
# =============================================================================

"""
---
Type: ExtensionInterface
Layer: L2
Domain: Z-Extension
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [extension, manifest, interface, metadata]
---

扩展清单接口 - D-Extension Phase 3

定义BOS扩展的清单格式和元数据结构
"""


from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExtensionManifest:
    """描述BOS扩展的清单

    Attributes:
        name: 扩展名称 (唯一标识)
        version: 语义化版本号 (如 "1.0.0")
        entry_point: 入口点模块路径 (如 "my_extension.plugin")
        dependencies: 依赖的其他扩展名称列表
        description: 扩展描述
        author: 作者信息
        license: 许可证
        min_bos_version: 最低BOS版本要求
    """

    name: str
    version: str
    entry_point: str
    dependencies: list[str] = field(default_factory=list)
    description: str = ""
    author: str = ""
    license: str = "MIT"
    min_bos_version: str = "11.0.0"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ExtensionManifest:
        """从字典创建清单对象

        Args:
            data: 包含清单字段的字典

        Returns:
            ExtensionManifest实例

        Raises:
            ValueError: 缺少必需字段时
        """
        required = ["name", "version", "entry_point"]
        for field_name in required:
            if field_name not in data:
                raise ValueError(f"Missing required field: {field_name}")

        return cls(
            name=data["name"],
            version=data["version"],
            entry_point=data["entry_point"],
            dependencies=data.get("dependencies", []),
            description=data.get("description", ""),
            author=data.get("author", ""),
            license=data.get("license", "MIT"),
            min_bos_version=data.get("min_bos_version", "11.0.0"),
        )

    def to_dict(self) -> dict[str, Any]:
        """转换为字典格式

        Returns:
            包含所有字段的字典
        """
        return {
            "name": self.name,
            "version": self.version,
            "entry_point": self.entry_point,
            "dependencies": self.dependencies,
            "description": self.description,
            "author": self.author,
            "license": self.license,
            "min_bos_version": self.min_bos_version,
        }


@dataclass
class ExtensionCapability:
    """扩展能力声明

    描述扩展提供的具体功能和能力
    """

    capability_type: str
    description: str
    schema: dict[str, Any] | None = None


@dataclass
class ExtensionHealth:
    """扩展健康状态

    运行时健康检查结果
    """

    status: str  # "healthy", "degraded", "unhealthy"
    message: str
    last_check: str
    metrics: dict[str, Any] = field(default_factory=dict)
