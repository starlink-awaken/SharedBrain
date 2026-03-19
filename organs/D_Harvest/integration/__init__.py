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

from .cognitive_provider import CognitiveLoopKnowledgeProvider
from .vector_sync import VectorSyncManager

__all__ = [
    "CognitiveLoopKnowledgeProvider",
    "VectorSyncManager",
]
