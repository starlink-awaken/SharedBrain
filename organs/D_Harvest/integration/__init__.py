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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---

"""
D-Harvest 集成模块 - 为其他域提供知识查询接口

提供：
- CognitiveLoopKnowledgeProvider: 为 CognitiveLoop 提供知识检索
- VectorSyncManager: 向量嵌入同步管理
- DownstreamTrigger: Markdown文件存储后的下游处理触发器
"""

from .auto_patch import (
    PATCH_VERSION,
    AutoPatcher,
    PatchStatus,
    auto_patch_cognitive_loop,
    get_patch_status,
    is_cognitive_loop_patched,
    unpatch_cognitive_loop,
)
from .cognitive_provider import CognitiveLoopKnowledgeProvider
from .downstream_trigger import (
    DownstreamTrigger,
    get_downstream_trigger,
    trigger_downstream_processing,
)
from .vector_sync import VectorSyncManager

__all__ = [
    "CognitiveLoopKnowledgeProvider",
    "VectorSyncManager",
    "auto_patch_cognitive_loop",
    "unpatch_cognitive_loop",
    "is_cognitive_loop_patched",
    "get_patch_status",
    "PatchStatus",
    "AutoPatcher",
    "PATCH_VERSION",
    # Knowledge Sync (事件驱动同步)
    "KnowledgeEvent",
    "KnowledgeCreatedEvent",
    "KnowledgeUpdatedEvent",
    "KnowledgeDeletedEvent",
    "KnowledgeEventType",
    "create_knowledge_event",
    "KnowledgeSyncEventBus",
    "EventBusConfig",
    "get_knowledge_sync_bus",
    "publish_knowledge_created",
    "IKnowledgeSubscriber",
    "BaseSubscriber",
    "SubscriberRegistry",
    "FactGraphSubscriber",
    "ImportResult",
    "WorkerSubscriber",
    "CacheInvalidationNotifier",
    # Downstream Processing
    "DownstreamTrigger",
    "get_downstream_trigger",
    "trigger_downstream_processing",
]

# Knowledge Sync imports
from .events import (
    KnowledgeCreatedEvent,
    KnowledgeDeletedEvent,
    KnowledgeEvent,
    KnowledgeEventType,
    KnowledgeUpdatedEvent,
    create_knowledge_event,
)
from .subscribers import (
    BaseSubscriber,
    IKnowledgeSubscriber,
    SubscriberRegistry,
)
from .subscribers.factgraph_subscriber import (
    FactGraphSubscriber,
    ImportResult,
)
from .subscribers.worker_subscriber import (
    CacheInvalidationNotifier,
    WorkerSubscriber,
)
from .sync_event_bus import (
    EventBusConfig,
    KnowledgeSyncEventBus,
    get_knowledge_sync_bus,
    publish_knowledge_created,
)
