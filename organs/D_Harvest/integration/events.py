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
# Events ≡ Module
# 内涵 ≝ {Events}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Events)}
# 功能 ⊢ {Init_Events, Execute_Events, Validate_Events}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# version: 1.0.0
# ---
"""
Knowledge Sync Events — 知识同步事件定义

定义知识变更事件类型，用于实时同步架构。
事件继承自BOSEvent以保持与现有EventBus兼容。
"""


import importlib
import time
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

# 导入现有BOSEvent作为基类
try:
    _event_bus_module = importlib.import_module("organs.D_Execution.organs.engine.event_bus")
    BOSEvent = _event_bus_module.BOSEvent  # type: ignore[misc,assignment]
except (ImportError, ModuleNotFoundError, AttributeError):
    # 降级：如果EventBus不可用，使用独立定义
    @dataclass
    class _BOSEvent:
        """降级BOSEvent定义"""
        event_type: str
        source: str
        payload: dict
        timestamp: float
        event_id: str
    BOSEvent = _BOSEvent


# =============================================================================
# 事件类型常量
# =============================================================================

class KnowledgeEventType:
    """知识事件类型常量"""
    CREATED = "knowledge_created"
    UPDATED = "knowledge_updated"
    DELETED = "knowledge_deleted"
    BATCH_CREATED = "knowledge_batch_created"


# =============================================================================
# 知识同步事件
# =============================================================================

@dataclass
class KnowledgeEvent(BOSEvent):
    """
    知识变更事件基类

    继承BOSEvent以保持与现有EventBus兼容。

    Attributes:
        event_type: 事件类型（KnowledgeEventType常量）
        source: 事件源（固定为"knowledge_store"）
        payload: 事件载荷，包含知识详情
        timestamp: 事件时间戳
        event_id: 事件唯一ID
    """
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    event_type: str = "knowledge_event"
    source: str = "knowledge_store"


@dataclass
class KnowledgeCreatedEvent(KnowledgeEvent):
    """知识创建事件 - 当新知识存储到KnowledgeStore时发布"""
    event_type: str = KnowledgeEventType.CREATED

    def __init__(
        self,
        item_id: int,
        uri: str,
        title: str,
        quality_score: float,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            event_type=KnowledgeEventType.CREATED,
            payload={
                "item_id": item_id,
                "uri": uri,
                "title": title,
                "quality_score": quality_score,
                "metadata": metadata or {},
            },
        )


@dataclass
class KnowledgeUpdatedEvent(KnowledgeEvent):
    """知识更新事件 - 当现有知识被修改时发布"""
    event_type: str = KnowledgeEventType.UPDATED

    def __init__(
        self,
        item_id: int,
        uri: str,
        title: str,
        quality_score: float,
        changes: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            event_type=KnowledgeEventType.UPDATED,
            payload={
                "item_id": item_id,
                "uri": uri,
                "title": title,
                "quality_score": quality_score,
                "changes": changes or {},
                "metadata": metadata or {},
            },
        )


@dataclass
class KnowledgeDeletedEvent(KnowledgeEvent):
    """知识删除事件 - 当知识被标记删除时发布"""
    event_type: str = KnowledgeEventType.DELETED

    def __init__(
        self,
        item_id: int,
        uri: str,
    ) -> None:
        super().__init__(
            event_type=KnowledgeEventType.DELETED,
            payload={
                "item_id": item_id,
                "uri": uri,
            },
        )


@dataclass
class KnowledgeBatchCreatedEvent(KnowledgeEvent):
    """批量知识创建事件 - 用于优化高吞吐场景"""
    event_type: str = KnowledgeEventType.BATCH_CREATED

    def __init__(
        self,
        items: list[dict[str, Any]],
    ) -> None:
        super().__init__(
            event_type=KnowledgeEventType.BATCH_CREATED,
            payload={
                "count": len(items),
                "items": items,
            },
        )


# =============================================================================
# 工厂函数
# =============================================================================

def create_knowledge_event(
    event_type: str,
    **kwargs: object
) -> KnowledgeEvent:
    """
    工厂函数：创建知识事件

    Args:
        event_type: 事件类型（KnowledgeEventType常量）
        **kwargs: 事件特定参数

    Returns:
        对应的KnowledgeEvent子类实例

    Raises:
        ValueError: 如果event_type无效
    """
    event_classes = {
        KnowledgeEventType.CREATED: KnowledgeCreatedEvent,
        KnowledgeEventType.UPDATED: KnowledgeUpdatedEvent,
        KnowledgeEventType.DELETED: KnowledgeDeletedEvent,
        KnowledgeEventType.BATCH_CREATED: KnowledgeBatchCreatedEvent,
    }

    event_class = event_classes.get(event_type)
    if event_class is None:
        raise ValueError(f"Unknown event type: {event_type}")

    return event_class(**kwargs)
