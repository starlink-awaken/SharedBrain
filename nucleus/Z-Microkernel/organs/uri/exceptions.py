"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for exceptions.py'
Tags:
- auto-metadata
---
"""

"""URI 相关异常类定义"""


class URIException(Exception):
    """URI 相关异常的基类"""

    pass


class URIFormatError(URIException):
    """URI 格式错误"""

    pass


class URISchemaViolation(URIException):
    """URI 违反 Schema 约束"""

    pass


class URIParseError(URIException):
    """URI 解析错误"""

    pass


class RouteConflictError(URIException):
    """路由冲突错误"""

    pass


class RouteNotFoundError(URIException):
    """路由未找到"""

    pass
