# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---
from __future__ import annotations

"""
D-Harvest 集成模块 - 为其他域提供知识查询接口

提供：
- CognitiveLoopKnowledgeProvider: 为 CognitiveLoop 提供知识检索
- VectorSyncManager: 向量嵌入同步管理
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
]
