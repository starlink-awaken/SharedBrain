from __future__ import annotations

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
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Exceptions ≡ Module
# 内涵 ≝ {Exceptions}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Exceptions)}
# 功能 ⊢ {Init_Exceptions, Execute_Exceptions, Validate_Exceptions}
# =============================================================================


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
