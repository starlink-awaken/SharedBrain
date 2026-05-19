from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for parser.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Parser ≡ Parser
# 内涵 ≝ {Parser}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Parser)}
# 功能 ⊢ {Init_Parser, Execute_Parser, Validate_Parser}
# =============================================================================


"""
URIParser - 统一 URI 解析器

提供 BOS-URI 的标准化解析、验证、规范化和构建功能。
所有 URI 操作必须通过此模块进行。
"""

import logging
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

_log = logging.getLogger(__name__)


class URing(Enum):
    """BOS 环层级定义 - 对应 R0-R5 环"""

    R0 = "R0"  # 核心公理环
    R1 = "R1"  # 意图层环
    R2 = "R2"  # 法律层环
    R3 = "R3"  # 协议层环
    R4 = "R4"  # 功能域环
    R5 = "R5"  # 工具/技能环


class DomainTier(Enum):
    """域层级定义 - 对应 L0-L4 架构"""

    SYS = "sys"  # 系统级 (L0)
    L0 = "l0"  # 基因组层
    L1 = "l1"  # 意图层
    L2 = "l2"  # 法律层
    L3 = "l3"  # 协议层
    L4 = "l4"  # 功能域层


@dataclass(frozen=True)
class ParsedURI:
    """解析后的 URI 结构"""

    ring: URing
    domain: DomainTier
    organ: str
    interface: str
    raw_uri: str
    normalized_uri: str

    @property
    def bos_uri(self) -> str:
        """返回标准 BOS-URI 格式"""
        return f"bos://{self.ring.value}/{self.domain.value}/{self.organ}:{self.interface}"


@dataclass
class ValidationResult:
    """URI 验证结果"""

    is_valid: bool
    errors: list[str]
    warnings: list[str]

    @classmethod
    def success(cls) -> ValidationResult:
        return cls(is_valid=True, errors=[], warnings=[])

    @classmethod
    def failure(cls, errors: list[str], warnings: list[str] = None) -> ValidationResult:
        return cls(is_valid=False, errors=errors, warnings=warnings or [])


class IURIParser(ABC):
    """URI 解析器接口 - 所有实现必须遵循此接口"""

    @abstractmethod
    def parse(self, uri: str) -> ParsedURI:
        """
        解析 URI 字符串为结构化对象

        Args:
            uri: BOS-URI 字符串，格式为 bos://{ring}/{domain}/{organ}:{interface}

        Returns:
            ParsedURI: 解析后的结构化 URI 对象

        Raises:
            URIFormatError: URI 格式错误
            URISchemaViolation: URI 违反 Schema 约束
        """
        pass

    @abstractmethod
    def validate(self, uri: str) -> ValidationResult:
        """
        验证 URI 是否符合 Schema 约束

        Args:
            uri: 待验证的 URI 字符串

        Returns:
            ValidationResult: 验证结果
        """
        pass

    @abstractmethod
    def normalize(self, uri: str) -> str:
        """
        规范化 URI

        - 统一大小写
        - 移除冗余字符
        - 标准化格式

        Args:
            uri: 待规范化的 URI

        Returns:
            str: 规范化后的 URI
        """
        pass

    @abstractmethod
    def build(self, ring: str, domain: str, organ: str, interface: str) -> str:
        """
        从组件构建 BOS-URI

        Args:
            ring: 环层级 (R0-R5)
            domain: 域层级 (sys, l0-l4)
            organ: 器官名称
            interface: 接口名称

        Returns:
            str: 构建的 BOS-URI 字符串
        """
        pass


class URIParser(IURIParser):
    """
    BOS-URI 统一解析器实现

    支持格式：bos://{ring}/{domain}/{organ}:{interface}

    示例:
        >>> parser = URIParser()
        >>> parsed = parser.parse("bos://R3/l2/D-Immunity:audit")
        >>> parsed.ring
        URing.R3
        >>> parsed.bos_uri
        'bos://R3/l2/D-Immunity:audit'
    """

    # URI 模式定义
    URI_PATTERN = re.compile(
        r"^bos://"
        r"(?P<ring>R[0-5])/"  # 环层级：R0-R5
        r"(?P<domain>(sys|l[0-4]))/"  # 域层级：sys, l0-l4
        r"(?P<organ>[a-z][a-z0-9_-]*)"  # 器官名：小写，字母开头，支持中划线
        r"(:(?P<interface>[a-z][a-z0-9_-]*|__default__))?$",  # 接口名：可选，支持中划线或__default__
        re.IGNORECASE,
    )

    # 命名约束
    ORGAN_MAX_LENGTH = 64
    INTERFACE_MAX_LENGTH = 64
    RESERVED_NAMES = {"sys", "core", "kernel", "init", "boot"}

    def __init__(self, schema_path: str | None = None):
        """
        初始化解析器

        Args:
            schema_path: 可选的自定义 Schema 路径
        """
        self._schema_path = schema_path
        self._compiled_schema = self._load_schema()

    def parse(self, uri: str) -> ParsedURI:
        """解析 URI 为结构化对象"""
        from .exceptions import URIFormatError, URISchemaViolation

        if not uri or not isinstance(uri, str):
            raise URIFormatError(f"URI 必须是非空字符串：{uri}")

        # 规范化输入
        normalized = self.normalize(uri)

        # 模式匹配
        match = self.URI_PATTERN.match(normalized)
        if not match:
            raise URIFormatError(
                f"URI 格式错误：{uri}\n"
                f"期望格式：bos://{{ring}}/{{domain}}/{{organ}}:{{interface}}\n"
                f"示例：bos://R3/l2/D-Immunity:audit"
            )

        # 提取组件
        ring_str = match.group("ring").upper()
        domain_str = match.group("domain").lower()
        organ = match.group("organ")
        interface = match.group("interface") or "__default__"

        # 转换为枚举
        try:
            ring = URing(ring_str)
        except ValueError:
            raise URISchemaViolation(f"无效的环层级：{ring_str}") from None

        try:
            domain = DomainTier(domain_str)
        except ValueError:
            raise URISchemaViolation(f"无效的域层级：{domain_str}") from None

        # 验证命名约束
        self._validate_naming_constraints(organ, interface)

        return ParsedURI(
            ring=ring,
            domain=domain,
            organ=organ,
            interface=interface,
            raw_uri=uri,
            normalized_uri=normalized,
        )

    def validate(self, uri: str) -> ValidationResult:
        """验证 URI"""
        from .exceptions import URIFormatError, URISchemaViolation

        errors = []
        warnings = []

        try:
            # 尝试解析 - 如果失败则记录错误
            self.parse(uri)
        except URIFormatError as e:
            errors.append(f"格式错误：{str(e)}")
        except URISchemaViolation as e:
            errors.append(f"Schema 违规：{str(e)}")

        # 额外验证规则
        if not errors:
            # 检查是否为已知保留 URI
            parsed = self.parse(uri)
            if parsed.organ.lower() in self.RESERVED_NAMES:
                warnings.append(f"器官名 '{parsed.organ}' 是保留名称")

            # 检查长度
            if len(parsed.organ) > self.ORGAN_MAX_LENGTH:
                errors.append(f"器官名过长：{len(parsed.organ)} > {self.ORGAN_MAX_LENGTH}")

            if len(parsed.interface) > self.INTERFACE_MAX_LENGTH:
                errors.append(f"接口名过长：{len(parsed.interface)} > {self.INTERFACE_MAX_LENGTH}")

        if errors:
            return ValidationResult.failure(errors, warnings)
        return ValidationResult.success()

    def normalize(self, uri: str) -> str:
        """规范化 URI"""
        from .exceptions import URIFormatError

        if not uri:
            raise URIFormatError("URI 不能为空")

        # 移除首尾空白
        uri = uri.strip()

        # 统一小写（bos:// 前缀保留）- 支持大小写不敏感
        uri_lower = uri.lower()
        if uri_lower.startswith("bos://"):
            prefix = "bos://"
            rest = uri[6:].lower()
            # 移除冗余斜杠，但保留第一个斜杠作为分隔符
            rest = rest.lstrip("/")
            # 将多个连续斜杠替换为单个
            rest = re.sub(r"/+", "/", rest)
            uri = prefix + rest
        else:
            uri = uri_lower
            # 移除冗余斜杠
            uri = re.sub(r"/+", "/", uri)

        # 确保格式正确 - 检查最后一部分是否有接口
        # 格式：bos://ring/domain/organ:interface
        # 需要检查 / 之后的部分是否有:
        parts = uri.split("/")
        last_part = parts[-1] if parts else ""
        if ":" not in last_part:
            # 如果没有接口部分，添加默认接口
            uri = uri + ":__default__"

        return uri

    def build(self, ring: str, domain: str, organ: str, interface: str) -> str:
        """从组件构建 URI"""
        from .exceptions import URISchemaViolation

        # 验证组件
        ring_upper = ring.upper()
        if not re.match(r"^R[0-5]$", ring_upper):
            raise URISchemaViolation(f"无效的环层级：{ring}")

        domain_lower = domain.lower()
        if domain_lower not in {"sys", "l0", "l1", "l2", "l3", "l4"}:
            raise URISchemaViolation(f"无效的域层级：{domain}")

        organ_lower = organ.lower()
        if not re.match(r"^[a-z][a-z0-9_-]*$", organ_lower):
            raise URISchemaViolation(f"无效的器官名：{organ}")

        interface_lower = interface.lower()
        if not re.match(r"^[a-z][a-z0-9_-]*$", interface_lower):
            raise URISchemaViolation(f"无效的接口名：{interface}")

        return f"bos://{ring_upper}/{domain_lower}/{organ_lower}:{interface_lower}"

    def _load_schema(self) -> dict:
        """加载 Schema 定义"""
        # 默认 Schema
        schema = {
            "pattern": r"^bos://(R[0-5])/(sys|l[0-4])/([a-z][a-z0-9_]*)(:([a-z][a-z0-9_]*))?$",
            "constraints": {
                "ring": {"enum": ["R0", "R1", "R2", "R3", "R4", "R5"]},
                "domain": {"enum": ["sys", "l0", "l1", "l2", "l3", "l4"]},
                "organ": {"pattern": r"^[a-z][a-z0-9_]*$", "maxLength": 64},
                "interface": {"pattern": r"^[a-z][a-z0-9_]*$", "maxLength": 64},
            },
        }

        # 如果指定了自定义 Schema 路径，加载并合并
        if self._schema_path:
            try:
                import yaml

                with open(self._schema_path) as f:
                    custom_schema = yaml.safe_load(f)
                    schema = self._merge_schema(schema, custom_schema)
            except (yaml.YAMLError, ValueError, OSError, ImportError) as e:
                import warnings

                warnings.warn(f"无法加载自定义 Schema: {e}", stacklevel=2)

        return schema

    def _merge_schema(self, base: dict, custom: dict) -> dict:
        """合并 Schema"""
        merged = base.copy()
        for key, value in custom.items():
            if isinstance(value, dict) and key in merged and isinstance(merged[key], dict):
                merged[key] = self._merge_schema(merged[key], value)
            else:
                merged[key] = value
        return merged

    def _validate_naming_constraints(self, organ: str, interface: str) -> None:
        """验证命名约束"""
        from .exceptions import URISchemaViolation

        # 检查保留名
        if organ.lower() in self.RESERVED_NAMES:
            raise URISchemaViolation(f"器官名 '{organ}' 是保留名称，不可使用")

        # 检查非法前缀 - 但允许__default__ 作为默认接口
        if organ.startswith("_") or (interface.startswith("_") and interface != "__default__"):
            raise URISchemaViolation("名称不能以下划线开头")

        # 检查下划线结尾 - 但允许__default__ 作为默认接口
        if organ.endswith("_") or (interface.endswith("_") and interface != "__default__"):
            raise URISchemaViolation("名称不能以下划线结尾")
