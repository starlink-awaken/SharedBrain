"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for trigger_engine.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Trigger Engine ≡ Engine
# 内涵 ≝ {Trigger, Engine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TriggerEngine)}
# 功能 ⊢ {Trigger_Engine, Init_Trigger, Validate_Engine}
# =============================================================================


"""
TriggerEngine 触发器引擎实现

本模块实现了 Membrane 触发器引擎，负责：
1. 管理钩子生命周期
2. 执行 ON_ACCESS/PRE_WRITE/POST_WRITE 钩子
3. 处理条件触发器
4. 支持钩子优先级

钩子执行顺序:
1. ON_ACCESS (访问时验证)
2. PRE_WRITE (写前验证，可阻止写入)
3. [执行写入操作]
4. POST_WRITE (写后审计，不阻止操作)
"""

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .membrane_validator import MembraneValidator
from .models import Operation

_log = logging.getLogger(__name__)


class HookPhase(Enum):
    """钩子阶段"""

    ON_ACCESS = "on_access"
    PRE_WRITE = "pre_write"
    POST_WRITE = "post_write"
    TRIGGER = "trigger"


@dataclass
class HookRegistration:
    """钩子注册信息"""

    phase: HookPhase
    handler: Callable
    priority: int = 0
    filter_condition: str | None = None


class TriggerEngine:
    """
    触发器引擎实现

    职责:
    1. 管理钩子生命周期
    2. 执行 ON_ACCESS/PRE_WRITE/POST_WRITE 钩子
    3. 处理条件触发器
    4. 支持钩子优先级

    钩子执行顺序:
    1. ON_ACCESS (访问时验证)
    2. PRE_WRITE (写前验证，可阻止写入)
    3. [执行写入操作]
    4. POST_WRITE (写后审计，不阻止操作)
    """

    def __init__(self, validator: MembraneValidator):
        """
        初始化触发器引擎

        Args:
            validator: MembraneValidator 实例
        """
        self._validator = validator
        self._hooks: dict[HookPhase, list[HookRegistration]] = {
            HookPhase.ON_ACCESS: [],
            HookPhase.PRE_WRITE: [],
            HookPhase.POST_WRITE: [],
            HookPhase.TRIGGER: [],
        }
        self._lock = threading.RLock()

    def on_access(self, operation: Operation) -> bool:
        """
        ON_ACCESS 钩子 - 访问时验证

        Args:
            operation: 操作对象

        Returns:
            bool: 是否允许访问

        Example:
            >>> engine = TriggerEngine(validator)
            >>> op = Operation(...)
            >>> if engine.on_access(op):
            ...     # 允许访问
            ...     pass
            ... else:
            ...     # 访问被拒绝
            ...     pass
        """
        return self._execute_phase_hooks(HookPhase.ON_ACCESS, operation)

    def pre_write(self, operation: Operation) -> bool:
        """
        PRE_WRITE 钩子 - 写前验证

        Args:
            operation: 操作对象

        Returns:
            bool: 是否允许写入

        Example:
            >>> if engine.pre_write(op):
            ...     # 执行写入
            ...     perform_write()
            ...     engine.post_write(op)
        """
        return self._execute_phase_hooks(HookPhase.PRE_WRITE, operation)

    def post_write(self, operation: Operation) -> None:
        """
        POST_WRITE 钩子 - 写后审计

        Args:
            operation: 操作对象

        Example:
            >>> engine.post_write(op)  # 记录审计日志
        """
        self._execute_phase_hooks(HookPhase.POST_WRITE, operation, allow_reject=False)

    def trigger(self, condition: str, context: dict) -> bool:
        """
        条件触发器

        Args:
            condition: 条件表达式或触发器 ID
            context: 上下文数据

        Returns:
            bool: 条件是否满足且触发器执行成功

        Example:
            >>> context = {"user": "admin", "action": "delete"}
            >>> if engine.trigger("admin_action_required", context):
            ...     # 触发器执行成功
            ...     pass
        """
        # 检查条件
        if not self._validator.check_trigger_condition(condition, context):
            return False

        # 执行触发器动作
        result = self._validator.execute_trigger(condition, context)
        return result is not None

    def register_hook(
        self,
        phase: HookPhase,
        handler: Callable,
        priority: int = 0,
        filter_condition: str | None = None,
    ) -> None:
        """
        注册钩子

        Args:
            phase: 钩子阶段
            handler: 处理函数
            priority: 优先级 (数字越大越先执行)
            filter_condition: 可选的过滤条件

        Example:
            >>> def audit_logger(op: Operation):
            ...     _log.info(f"Operation: {op.id}")
            >>> engine.register_hook(HookPhase.POST_WRITE, audit_logger, priority=10)
        """
        registration = HookRegistration(
            phase=phase, handler=handler, priority=priority, filter_condition=filter_condition
        )

        with self._lock:
            hooks = self._hooks[phase]
            hooks.append(registration)
            # 按优先级排序
            hooks.sort(key=lambda h: h.priority, reverse=True)

        _log.debug(
            f"Registered hook {handler.__name__} for phase {phase.value} "
            f"with priority {priority}"
        )

    def unregister_hooks(self, phase: HookPhase, handler: Callable = None) -> int:
        """
        注销钩子

        Args:
            phase: 钩子阶段
            handler: 可选，只注销指定的处理函数

        Returns:
            int: 注销的钩子数量
        """
        with self._lock:
            hooks = self._hooks[phase]
            if handler is None:
                count = len(hooks)
                hooks.clear()
                return count
            else:
                original_count = len(hooks)
                hooks[:] = [h for h in hooks if h.handler != handler]
                return original_count - len(hooks)

    def clear_all_hooks(self) -> None:
        """清除所有钩子"""
        with self._lock:
            for phase in self._hooks:
                self._hooks[phase].clear()
        _log.info("Cleared all hooks")

    def get_hook_count(self, phase: HookPhase = None) -> int:
        """
        获取钩子数量

        Args:
            phase: 可选，只统计指定阶段的钩子

        Returns:
            int: 钩子数量
        """
        with self._lock:
            if phase is None:
                return sum(len(hooks) for hooks in self._hooks.values())
            return len(self._hooks[phase])

    def _execute_phase_hooks(
        self, phase: HookPhase, operation: Operation, allow_reject: bool = True
    ) -> bool:
        """
        执行阶段钩子

        Args:
            phase: 钩子阶段
            operation: 操作对象
            allow_reject: 是否允许钩子拒绝操作

        Returns:
            bool: 是否所有钩子都执行成功
        """
        with self._lock:
            hooks = list(self._hooks.get(phase, []))

        if not hooks:
            return True

        context = self._build_context(operation)

        for hook in hooks:
            # 检查过滤条件
            if hook.filter_condition:
                if not self._validator.check_trigger_condition(hook.filter_condition, context):
                    continue

            try:
                result = hook.handler(operation)

                if allow_reject and result is False:
                    _log.warning(
                        f"Hook {hook.handler.__name__} rejected operation {operation.id}"
                    )
                    return False
            except Exception as e:  # noqa: BLE001 — calls user hook handler; hook implementations may raise any exception
                _log.error(f"Hook {hook.handler.__name__} failed: {e}")
                if allow_reject:
                    return False

        return True

    def _build_context(self, operation: Operation) -> dict[str, Any]:
        """
        构建上下文

        Args:
            operation: 操作对象

        Returns:
            Dict: 上下文数据
        """
        return {
            "operation_id": operation.id,
            "source": operation.source,
            "target": operation.target,
            "operation_type": operation.operation_type,
            "payload": operation.payload,
            "timestamp": operation.timestamp.isoformat(),
        }
