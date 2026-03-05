"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
---
"""
import logging

"""
URI 统一解析器模块

提供 BOS-URI 的标准化解析、验证、规范化和路由功能。

使用示例:
    >>> from nucleus.Z_Microkernel.organs.uri import URIParser, RouteRegistry
    >>>
    >>> parser = URIParser()
    >>> parsed = parser.parse("bos://R3/l2/D-Immunity:audit")
    >>> _log.info(parsed.ring)
    URing.R3
    >>> _log.info(parsed.bos_uri)
    bos://R3/l2/D-Immunity:audit
    >>>
    >>> registry = RouteRegistry()
    >>> registry.register("bos://R3/l2/*:*", "default_handler")
    >>> target = registry.resolve("bos://R3/l2/D-Immunity:audit")
    >>> _log.info(target)
    Target(default_handler)

模块结构:
    - parser: URIParser 核心解析器
    - registry: RouteRegistry 路由注册表
    - validator: SchemaValidator 验证器
    - compatibility: 向后兼容层
    - exceptions: 异常类定义
"""

from .compatibility import (

_log = logging.getLogger(__name__)
    COMPATIBILITY_CONFIG,
    LegacyRouterAdapter,
    UnifiedURIRouter,
    deprecated,
    get_router,
    reset_router,
)
from .exceptions import (

_log = logging.getLogger(__name__)
    RouteConflictError,
    RouteNotFoundError,
    URIException,
    URIFormatError,
    URIParseError,
    URISchemaViolation,
)
from .parser import DomainTier, IURIParser, ParsedURI, URing, URIParser, ValidationResult
from .registry import Conflict, IRouteRegistry, RouteEntry, RouteRegistry, Target
from .validator import SchemaValidator

_log = logging.getLogger(__name__)

__all__ = [
    # Parser
    "URIParser",
    "IURIParser",
    "ParsedURI",
    "URing",
    "DomainTier",
    "ValidationResult",
    # Registry
    "RouteRegistry",
    "IRouteRegistry",
    "RouteEntry",
    "Target",
    "Conflict",
    # Validator
    "SchemaValidator",
    # Compatibility
    "LegacyRouterAdapter",
    "UnifiedURIRouter",
    "get_router",
    "reset_router",
    "deprecated",
    "COMPATIBILITY_CONFIG",
    # Exceptions
    "URIException",
    "URIFormatError",
    "URISchemaViolation",
    "URIParseError",
    "RouteConflictError",
    "RouteNotFoundError",
]

__version__ = "1.0.0"
