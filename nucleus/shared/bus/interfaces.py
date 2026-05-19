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
# Interfaces ≡ Module
# 内涵 ≝ {Interfaces}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Interfaces)}
# 功能 ⊢ {Init_Interfaces, Execute_Interfaces, Validate_Interfaces}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L2 (Shared Core)
Status: ACTIVE
Version: 1.0.0
Summary: 统一 Event Bus 接口 — M-D M1
---
[ADAPTER] IEventBus — 统一事件总线抽象接口

所有三套 Event Bus 实现（BOSEvent/EventType/KnowledgeEvent）
均通过适配器实现此接口，以实现跨总线通信。
"""


from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

# [ADAPTER] BOSEvent 为标准事件类型（RFC-044/049）
if TYPE_CHECKING:
    from .event_bus import BOSEvent  # noqa: F401


class IEventBus(ABC):
    """
    [ADAPTER] 统一事件总线接口

    最小公共 API，三套实现均通过适配器包装至此接口：

    方法说明:
        subscribe  — 按 URI pattern 订阅（BOSEvent 语义）
        publish    — 异步发布事件
        start      — 启动总线（如需要）
        stop       — 停止总线（如需要）

    适配器映射:
        nucleus/shared/bus/event_bus.py      → 自身已符合（无适配器）
        nucleus/Z_Microkernel/organs/event_bus.py → MicrokernelBusAdapter
        organs/D_Harvest/integration/sync_event_bus.py → HarvestBusAdapter
    """

    @abstractmethod
    def subscribe(self, pattern: str, callback: Callable[[Any], Any]) -> None:
        """订阅符合 URI pattern 的事件。pattern 支持 fnmatch 通配符。"""
        ...

    @abstractmethod
    async def publish(self, event: Any) -> None:
        """异步发布事件。event 应为 BOSEvent。"""
        ...

    def start(self) -> None:  # noqa: B027
        """启动总线（如有后台循环）。默认空实现。"""
        ...

    # [TD-21] stop()签名与IEventBus接口一致（异步），concrete实现必须也是async def
    async def stop(self, timeout: float = 5.0) -> None:  # type: ignore[unused-ignore]  # noqa: B027
        """停止总线（如有后台循环）。默认空实现。

        Args:
            timeout: 等待任务完成的最大秒数。
        """
        ...


# =============================================================================
# 重新导出标准事件类型，方便所有适配器引用
# =============================================================================

def get_bosevent() -> type:
    """延迟导入 BOSEvent，避免循环依赖。"""
    from .event_bus import BOSEvent
    return BOSEvent


__all__ = [
    "IEventBus",
    "get_bosevent",
]
