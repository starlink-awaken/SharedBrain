"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Builder'
Constraint: '[!!] KNOWLEDGE_PRESERVATION'
Summary: KnowledgeDistillationPipeline — 原始数据→知识提取→FactGraph存储→归档
Tags:
- knowledge
- distillation
- pipeline
- ml
Authority: docs/improvement_plan_unified.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Knowledge Pipeline ≡ Pipeline
# 内涵 ≝ {Data, Quality, Extraction, Storage, Archival}
# 外延 ≝ {p | p ∈ D-Excretion ∧ distills(p, Knowledge)}
# 功能 ⊢ {ExtractKnowledge, ScoreImportance, StoreToFactGraph, ArchiveSource}
# =============================================================================

import json
import logging
import hashlib
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pipeline Stage Interfaces
# ---------------------------------------------------------------------------

class PipelineStage(ABC):
    """Pipeline stage interface"""
    
    @abstractmethod
    def process(self, data: PipelineContext) -> PipelineContext:
        """Process data and return updated context"""
        pass


@dataclass
class PipelineContext:
    """Pipeline execution context"""
    source_id: str
    source_domain: str
    raw_data: Any
    metadata: dict = field(default_factory=dict)
    quality_score: float = 0.0
    importance_score: float = 0.0
    extracted_knowledge: list[dict] = field(default_factory=list)
    factgraph_ids: list[str] = field(default_factory=list)
    archive_decision: str = "keep"  # keep, compress, delete
    errors: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 1: Data Quality Assessment
# ---------------------------------------------------------------------------

class DataQualityAssessment(PipelineStage):
    """评估原始数据质量"""
    
    def process(self, ctx: PipelineContext) -> PipelineContext:
        """评估数据质量"""
        data = ctx.raw_data
        scores = {
            "completeness": self._score_completeness(data),
            "consistency": self._score_consistency(data),
            "timeliness": self._score_timeliness(data),
            "uniqueness": self._score_uniqueness(data),
        }
        
        # 加权平均
        weights = {"completeness": 0.3, "consistency": 0.3, "timeliness": 0.2, "uniqueness": 0.2}
        ctx.quality_score = sum(scores[k] * weights[k] for k in scores)
        
        ctx.metadata["quality_breakdown"] = scores
        _log.info(f"Quality assessment for {ctx.source_id}: {ctx.quality_score:.2f}")
        return ctx
    
    def _score_completeness(self, data: Any) -> float:
        """完整性评分"""
        if isinstance(data, dict):
            filled = sum(1 for v in data.values() if v is not None and v != "")
            return filled / max(len(data), 1)
        return 1.0
    
    def _score_consistency(self, data: Any) -> float:
        """一致性评分"""
        # 检查数据类型一致性
        return 1.0  # 简化实现
    
    def _score_timeliness(self, data: Any) -> float:
        """时效性评分"""
        if isinstance(data, dict):
            timestamp = data.get("timestamp") or data.get("created_at")
            if timestamp:
                age_days = (time.time() - timestamp) / 86400
                # 越新越好，指数衰减
                import math
                return math.exp(-age_days / 365)
        return 0.5
    
    def _score_uniqueness(self, data: Any) -> float:
        """唯一性评分 (基于内容哈希)"""
        content_hash = hashlib.md5(json.dumps(data, default=str).encode()).hexdigest()
        # 这里可以查询数据库检查重复
        return 1.0  # 假设唯一


# ---------------------------------------------------------------------------
# Stage 2: Importance Scoring Engine
# ---------------------------------------------------------------------------

class ImportanceScoringEngine(PipelineStage):
    """重要性评分引擎 (基于规则和启发式)"""
    
    # 域重要性权重
    DOMAIN_WEIGHTS = {
        "D-Governance": 1.0,
        "D-Economy": 0.9,
        "D-Execution": 0.9,
        "D-Memory": 0.8,
        "D-Immunity": 0.8,
        "D-Genesis": 0.7,
        "D-Gateway": 0.6,
        "D-Monitoring": 0.5,
        "D-Harvest": 0.5,
        "D-KnowledgeIntegration": 0.5,
        "D-Logos": 0.4,
        "D-Excretion": 0.3,
    }
    
    def process(self, ctx: PipelineContext) -> PipelineContext:
        """计算重要性分数"""
        factors = {
            "domain": self._score_domain(ctx.source_domain),
            "access_frequency": self._score_access_frequency(ctx),
            "reference_count": self._score_references(ctx),
            "quality": ctx.quality_score,
        }
        
        # 加权计算
        weights = {"domain": 0.3, "access_frequency": 0.3, "reference_count": 0.2, "quality": 0.2}
        ctx.importance_score = sum(factors[k] * weights[k] for k in factors)
        
        ctx.metadata["importance_factors"] = factors
        _log.info(f"Importance score for {ctx.source_id}: {ctx.importance_score:.2f}")
        return ctx
    
    def _score_domain(self, domain: str) -> float:
        """基于域的重要性"""
        return self.DOMAIN_WEIGHTS.get(domain, 0.5)
    
    def _score_access_frequency(self, ctx: PipelineContext) -> float:
        """基于访问频率"""
        access_count = ctx.metadata.get("access_count", 0)
        # 对数压缩
        import math
        return min(math.log1p(access_count) / 5, 1.0)
    
    def _score_references(self, ctx: PipelineContext) -> float:
        """基于被引用次数"""
        ref_count = ctx.metadata.get("reference_count", 0)
        import math
        return min(math.log1p(ref_count) / 3, 1.0)


# ---------------------------------------------------------------------------
# Stage 3: Knowledge Extraction
# ---------------------------------------------------------------------------

class KnowledgeExtraction(PipelineStage):
    """知识提取 (从原始数据中提取结构化知识)"""
    
    def process(self, ctx: PipelineContext) -> PipelineContext:
        """提取知识"""
        if ctx.quality_score < 0.3 or ctx.importance_score < 0.2:
            _log.info(f"Skipping knowledge extraction for {ctx.source_id} (low quality/importance)")
            return ctx
        
        # 提取三元组
        triples = self._extract_triples(ctx.raw_data, ctx.source_id)
        
        # 提取实体
        entities = self._extract_entities(ctx.raw_data)
        
        ctx.extracted_knowledge = [
            {"type": "triple", "data": t} for t in triples
        ] + [
            {"type": "entity", "data": e} for e in entities
        ]
        
        _log.info(f"Extracted {len(ctx.extracted_knowledge)} knowledge items from {ctx.source_id}")
        return ctx
    
    def _extract_triples(self, data: Any, source_id: str) -> list[dict]:
        """提取(subject, predicate, object)三元组"""
        triples = []
        
        if isinstance(data, dict):
            subject = data.get("id") or data.get("name") or source_id
            
            for key, value in data.items():
                if key in ["id", "name"]:
                    continue
                if isinstance(value, (str, int, float, bool)):
                    triples.append({
                        "subject": str(subject),
                        "predicate": key,
                        "object": str(value),
                        "confidence": 0.9,
                    })
        
        return triples
    
    def _extract_entities(self, data: Any) -> list[dict]:
        """提取实体"""
        entities = []
        
        if isinstance(data, dict):
            entity_types = {
                "agent_id": "Agent",
                "task_id": "Task",
                "domain": "Domain",
                "organ": "Organ",
            }
            
            for key, value in data.items():
                if key in entity_types and value:
                    entities.append({
                        "id": str(value),
                        "type": entity_types[key],
                        "source": data.get("source_id", "unknown"),
                    })
        
        return entities


# ---------------------------------------------------------------------------
# Stage 4: FactGraph Integration
# ---------------------------------------------------------------------------

class FactGraphIntegration(PipelineStage):
    """将提取的知识存储到FactGraph"""
    
    def process(self, ctx: PipelineContext) -> PipelineContext:
        """存储到FactGraph"""
        if not ctx.extracted_knowledge:
            return ctx
        
        fact_ids = []
        
        for item in ctx.extracted_knowledge:
            try:
                if item["type"] == "triple":
                    fact_id = self._store_triple(item["data"], ctx)
                    if fact_id:
                        fact_ids.append(fact_id)
                elif item["type"] == "entity":
                    fact_id = self._store_entity(item["data"], ctx)
                    if fact_id:
                        fact_ids.append(fact_id)
            except Exception as e:
                _log.warning(f"Failed to store knowledge item: {e}")
                ctx.errors.append(str(e))
        
        ctx.factgraph_ids = fact_ids
        _log.info(f"Stored {len(fact_ids)} facts to FactGraph for {ctx.source_id}")
        return ctx
    
    def _store_triple(self, triple: dict, ctx: PipelineContext) -> str | None:
        """存储三元组到FactGraph (模拟)"""
        # 实际实现需要调用D-Memory的FactGraph API
        fact_id = f"fact:{ctx.source_domain}:{hashlib.md5(json.dumps(triple).encode()).hexdigest()[:12]}"
        return fact_id
    
    def _store_entity(self, entity: dict, ctx: PipelineContext) -> str | None:
        """存储实体到FactGraph (模拟)"""
        fact_id = f"entity:{ctx.source_domain}:{entity['id']}"
        return fact_id


# ---------------------------------------------------------------------------
# Stage 5: Tiered Archival
# ---------------------------------------------------------------------------

class TieredArchival(PipelineStage):
    """分层归档决策"""
    
    class Tier(Enum):
        HOT = "hot"       # 立即访问
        WARM = "warm"     # 快速访问
        COLD = "cold"     # 慢速访问
        GLACIER = "glacier"  # 深度归档
    
    def process(self, ctx: PipelineContext) -> PipelineContext:
        """决定归档策略"""
        # 基于重要性评分决定存储层级
        if ctx.importance_score > 0.8:
            tier = self.Tier.HOT
            decision = "keep"
        elif ctx.importance_score > 0.5:
            tier = self.Tier.WARM
            decision = "keep"
        elif ctx.importance_score > 0.2:
            tier = self.Tier.COLD
            decision = "compress"
        else:
            tier = self.Tier.GLACIER
            decision = "delete" if ctx.quality_score < 0.2 else "compress"
        
        ctx.archive_decision = decision
        ctx.metadata["storage_tier"] = tier.value
        
        _log.info(f"Archival decision for {ctx.source_id}: {decision} (tier={tier.value})")
        return ctx


# ---------------------------------------------------------------------------
# Knowledge Distillation Pipeline
# ---------------------------------------------------------------------------

class KnowledgeDistillationPipeline(BaseMembrane):
    """知识蒸馏流水线
    
    5阶段流水线:
    1. DataQualityAssessment - 评估数据质量
    2. ImportanceScoringEngine - 计算重要性
    3. KnowledgeExtraction - 提取知识
    4. FactGraphIntegration - 存储到FactGraph
    5. TieredArchival - 分层归档决策
    """
    
    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/knowledge_distillation_pipeline.py")
        
        self.stages: list[PipelineStage] = [
            DataQualityAssessment(),
            ImportanceScoringEngine(),
            KnowledgeExtraction(),
            FactGraphIntegration(),
            TieredArchival(),
        ]
        
        self._processed_count = 0
        self._error_count = 0
    
    def process(self, source_id: str, source_domain: str, raw_data: Any, metadata: dict | None = None) -> PipelineContext:
        """处理单个数据项"""
        ctx = PipelineContext(
            source_id=source_id,
            source_domain=source_domain,
            raw_data=raw_data,
            metadata=metadata or {},
        )
        
        for stage in self.stages:
            try:
                ctx = stage.process(ctx)
            except Exception as e:
                _log.error(f"Pipeline stage {type(stage).__name__} failed for {source_id}: {e}")
                ctx.errors.append(f"{type(stage).__name__}: {e}")
                self._error_count += 1
        
        self._processed_count += 1
        return ctx
    
    def process_batch(
        self, 
        items: list[tuple[str, str, Any, dict]],
        eu_budget: float = 100.0
    ) -> list[PipelineContext]:
        """批量处理 (带EU预算控制)"""
        results = []
        eu_per_item = eu_budget / max(len(items), 1)
        
        for source_id, domain, data, meta in items:
            # 检查EU预算
            if eu_per_item < 1.0:
                _log.warning(f"Low EU budget per item: {eu_per_item}")
            
            ctx = self.process(source_id, domain, data, meta)
            results.append(ctx)
        
        return results
    
    def get_statistics(self) -> dict:
        """获取流水线统计"""
        return {
            "processed_count": self._processed_count,
            "error_count": self._error_count,
            "success_rate": (self._processed_count - self._error_count) / max(self._processed_count, 1),
            "stage_count": len(self.stages),
        }


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

__all__ = [
    "KnowledgeDistillationPipeline",
    "PipelineStage",
    "PipelineContext",
    "DataQualityAssessment",
    "ImportanceScoringEngine",
    "KnowledgeExtraction",
    "FactGraphIntegration",
    "TieredArchival",
]
