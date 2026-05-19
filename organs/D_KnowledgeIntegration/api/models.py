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
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
API数据模型定义

定义FastAPI使用的请求/响应数据模型。
"""


from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

# ============================================================================
# 知识查询API
# ============================================================================


class KnowledgeQueryRequest(BaseModel):
    """知识查询请求"""

    query: str = Field(..., description="查询文本或节点ID")
    query_type: str = Field(default="semantic", description="查询类型: semantic|triple|subject")
    max_depth: int = Field(default=2, ge=1, le=5, description="三元组遍历深度")
    limit: int = Field(default=100, ge=1, le=1000, description="结果数量限制")
    min_quality: float = Field(default=0.6, ge=0.0, le=1.0, description="最低质量分数")
    time_window_hours: int | None = Field(default=None, description="时间窗口(小时)")


class KnowledgeTriple(BaseModel):
    """知识三元组"""

    subject: str
    predicate: str
    obj: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class KnowledgeQueryResponse(BaseModel):
    """知识查询响应"""

    triples: list[KnowledgeTriple]
    metadata: dict[str, Any] = Field(default_factory=dict)
    total_count: int = 0
    query_time_ms: float = 0.0


# ============================================================================
# 时效性管理API
# ============================================================================


class FreshnessCheckRequest(BaseModel):
    """时效性检查请求"""

    subject: str = Field(..., description="知识节点ID")
    category: str = Field(default="default", description="知识类别")


class FreshnessUpdateRequest(BaseModel):
    """时效性更新请求"""

    subject: str = Field(..., description="知识节点ID")
    category: str = Field(default="default", description="知识类别")


class FreshnessStatsResponse(BaseModel):
    """时效性统计响应"""

    total_items: int
    fresh_items: int
    stale_items: int
    categories: dict[str, dict[str, int]]


# ============================================================================
# 模式提取API
# ============================================================================


class PatternExtractionRequest(BaseModel):
    """模式提取请求"""

    domain: str | None = Field(default=None, description="领域过滤")
    time_window_start: float | None = Field(default=None, description="时间窗口开始")
    time_window_end: float | None = Field(default=None, description="时间窗口结束")
    min_confidence: float = Field(default=0.7, ge=0.0, le=1.0, description="最小置信度")
    min_frequency: int = Field(default=3, ge=1, description="最小频率")
    pattern_types: list[str] = Field(
        default=["SUCCESS", "FAILURE", "TREND", "CORRELATION"], description="模式类型"
    )


class EvolutionPattern(BaseModel):
    """进化模式"""

    pattern_id: str
    pattern_type: str
    facts: list[tuple[str, str, str]]
    confidence: float
    frequency: int
    source_context: dict[str, Any]
    extracted_at: float
    validated: bool = False


class PatternExtractionResponse(BaseModel):
    """模式提取响应"""

    patterns: list[EvolutionPattern]
    metadata: dict[str, Any] = Field(default_factory=dict)
    total_count: int = 0
    extraction_time_ms: float = 0.0


# ============================================================================
# 通用响应模型
# ============================================================================


class HealthResponse(BaseModel):
    """健康检查响应"""

    status: str
    version: str
    components: dict[str, str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """错误响应"""

    error: str
    detail: str | None = None
    error_code: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
