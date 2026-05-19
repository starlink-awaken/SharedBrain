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
# layer: index
# status: active
# ---
"""
增量索引模块

提供自动索引管理功能，无需手动重建索引。

主要组件:
- AutoIndexManager: 自动索引管理器
- IndexHealthChecker: 索引健康检查器
- BM25IndexUpdater: BM25索引更新器
- VectorIndexUpdater: 向量索引更新器

使用示例:
    from organs.D_Harvest.index import AutoIndexManager

    manager = AutoIndexManager()
    await manager.on_knowledge_change(
        action="create",
        item_id=123,
        data={"title": "Hello", "body": "World"}
    )
"""

from .auto_indexer import (
    AutoIndexManager,
    BM25IndexUpdater,
    IndexChangeEvent,
    IndexUpdater,
    VectorIndexUpdater,
)

# health_checker 在 P1-5 中实现
from .health_checker import (
    HealthReport,
    IndexHealthChecker,
    check_index_health,
    repair_indexes,
)
from .vector_pipeline import (
    EmbeddingResult,
    PipelineStats,
    VectorEmbeddingPipeline,
    get_vector_pipeline,
)

__all__ = [
    "AutoIndexManager",
    "IndexUpdater",
    "BM25IndexUpdater",
    "VectorIndexUpdater",
    "IndexChangeEvent",
    # 健康检查
    "IndexHealthChecker",
    "HealthReport",
    "check_index_health",
    "repair_indexes",
    # 向量流水线
    "VectorEmbeddingPipeline",
    "EmbeddingResult",
    "PipelineStats",
    "get_vector_pipeline",
]
