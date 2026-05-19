from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for error_boundary.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Error Boundary ≡ Module
# 内涵 ≝ {Error, Boundary}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ErrorBoundary)}
# 功能 ⊢ {Error_Boundary, Init_Error, Validate_Boundary}
# =============================================================================


"""全局错误边界实现"""

import functools
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from threading import local
from typing import Any, TypeVar

T = TypeVar("T")

# DI container support — lazy fallback to module-level singletons
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import get_container

    _di_container = get_container()
    _USE_DI = True
except ImportError:
    _USE_DI = False

from .exceptions import ExecutionException, SharedBrainException

_log = logging.getLogger(__name__)


@dataclass
class Result:
    """
    计算结果封装

    用于错误边界内的返回值封装。

    使用示例:
        >>> result = boundary.execute(risky_function)
        >>> if result.is_success:
        ...     process(result.value)
        ... else:
        ...     handle_error(result.error)
    """

    success: bool
    value: T | None = None
    error: SharedBrainException | None = None
    metadata: dict = field(default_factory=dict)

    @property
    def is_success(self) -> bool:
        return self.success

    @classmethod
    def ok(cls, value: T, **metadata) -> Result[T]:
        return cls(success=True, value=value, metadata=metadata)

    @classmethod
    def err(cls, error: SharedBrainException, **metadata) -> Result[T]:
        return cls(success=False, error=error, metadata=metadata)

    def map(self, fn: Callable[[T], Any]) -> Result:
        """映射成功结果"""
        if self.success:
            try:
                return Result.ok(fn(self.value))
            except Exception as e:  # noqa: BLE001
                return Result.err(error_from_exception(e))
        return self

    def unwrap(self) -> T:
        """解包结果，失败则抛出异常"""
        if self.success:
            return self.value
        raise self.error

    def unwrap_or(self, default: T) -> T:
        """解包结果，失败则返回默认值"""
        if self.success:
            return self.value
        return default


class _ThreadLocalState(local):
    """线程本地状态"""

    def __init__(self):
        self._exceptions: list[SharedBrainException] = []
        self._error_handler: Callable | None = None


class ErrorBoundary:
    """
    全局错误边界

    捕获并隔离错误，防止异常传播到系统外层。

    使用示例:
        >>> boundary = ErrorBoundary()
        >>>
        >>> # 执行函数
        >>> result = boundary.execute(risky_function, arg1, arg2)
        >>>
        >>> # 注册错误处理器
        >>> boundary.on_error(log_and_continue)
        >>>
        >>> # 获取未处理异常
        >>> exceptions = boundary.get_unhandled_exceptions()
    """

    def __init__(self, name: str = "default"):
        self._name = name
        self._state = _ThreadLocalState()
        self._error_handlers: list[Callable[[SharedBrainException], Any]] = []

    def execute(self, fn: Callable[..., T], *args, default: T | None = None, **kwargs) -> Result[T]:
        """
        在边界内执行函数

        Args:
            fn: 待执行的函数
            *args: 函数参数
            default: 错误时的默认返回值
            **kwargs: 函数关键字参数

        Returns:
            Result[T]: 执行结果
        """
        try:
            result = fn(*args, **kwargs)
            return Result.ok(result)

        except SharedBrainException as e:
            self._handle_exception(e)
            return Result.err(e)

        except Exception as e:  # noqa: BLE001
            # 将普通异常包装为 SharedBrainException
            wrapped = error_from_exception(e)
            self._handle_exception(wrapped)
            return Result.err(wrapped)

    def on_error(self, handler: Callable[[SharedBrainException], Any]):
        """
        注册错误处理器

        Args:
            handler: 错误处理函数
        """
        self._error_handlers.append(handler)

    def get_unhandled_exceptions(self) -> list[SharedBrainException]:
        """
        获取所有未处理的异常

        Returns:
            list[SharedBrainException]: 异常列表
        """
        return list(self._state._exceptions)

    def clear(self):
        """清除错误状态"""
        self._state._exceptions.clear()

    def _handle_exception(self, exception: SharedBrainException):
        """处理异常"""
        # 记录异常
        self._state._exceptions.append(exception)

        # 调用注册的处理器
        for handler in self._error_handlers:
            try:
                handler(exception)
            except Exception:  # noqa: BLE001
                # 处理器自身不应抛出异常
                pass


# 全局错误边界实例
_global_boundaries: dict[str, ErrorBoundary] = {}


def _get_global_boundaries() -> dict[str, ErrorBoundary]:
    """获取全局边界字典 - DI容器兼容层"""
    if _USE_DI:
        try:
            return _di_container.resolve(dict)  # type: ignore
        except Exception:  # noqa: BLE001
            pass
    return _global_boundaries


def get_boundary(name: str = "default") -> ErrorBoundary:
    """获取或创建全局错误边界"""
    boundaries = _get_global_boundaries()
    if name not in boundaries:
        boundaries[name] = ErrorBoundary(name)
    return boundaries[name]


def error_from_exception(e: Exception) -> SharedBrainException:
    """
    将普通异常包装为 SharedBrainException

    Args:
        e: 原始异常

    Returns:
        SharedBrainException: 包装后的异常
    """
    return ExecutionException(message=str(e), cause=e).with_context(
        original_exception=e.__class__.__name__
    )


def boundary(name: str = "default"):
    """
    错误边界装饰器

    使用示例:
        >>> @boundary("api")
        ... def api_handler(request):
        ...     return process_request(request)
    """

    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            boundary_instance = get_boundary(name)
            return boundary_instance.execute(fn, *args, **kwargs)

        return wrapper

    return decorator
