from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypedDict, cast

import numpy as np

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/organs/mapping_engine.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Mapping Engine ≡ Engine
# 内涵 ≝ {Mapping, Engine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, MappingEngine)}
# 功能 ⊢ {Mapping_Engine, Init_Mapping, Validate_Engine}
# =============================================================================


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Execution
Constraint: "[!!] MAPPING_ENGINE"
Summary: '映射引擎 - 建立域之间的知识映射'
Tags:
- mapping
- transformation
- alignment
- semantic
"""
_log = logging.getLogger(__name__)


class KnowledgeEntity(TypedDict, total=False):
    entity_id: str
    entity_type: str
    name: str
    properties: dict[str, Any]


class KnowledgeRelation(TypedDict, total=False):
    relation_id: str
    relation_type: str
    source_entity: str
    target_entity: str
    properties: dict[str, Any]
    weight: float


class KnowledgePayload(TypedDict, total=False):
    entities: list[KnowledgeEntity]
    relations: list[KnowledgeRelation]


class MappingContext(TypedDict, total=False):
    confidence_boost: float
    domain_similarity: float


def _require_payload(payload: object, field_name: str) -> KnowledgePayload:
    if not isinstance(payload, dict):
        raise TypeError(f"{field_name} must be dict")
    entities = payload.get("entities", [])
    relations = payload.get("relations", [])
    if not isinstance(entities, list) or not all(isinstance(item, dict) for item in entities):
        raise TypeError(f"{field_name}.entities must be list[dict]")
    if not isinstance(relations, list) or not all(isinstance(item, dict) for item in relations):
        raise TypeError(f"{field_name}.relations must be list[dict]")
    return cast(KnowledgePayload, payload)


def _require_context(context: object) -> MappingContext | None:
    if context is None:
        return None
    if not isinstance(context, dict):
        raise TypeError("context must be dict or None")
    return cast(MappingContext, context)


@dataclass
class EntityMapping:
    """实体映射"""

    mapping_id: str
    source_entity_id: str
    target_entity_id: str
    source_type: str
    target_type: str
    confidence: float
    mapping_type: str  # 'semantic', 'structural', 'context'
    metadata: dict[str, Any]


@dataclass
class RelationMapping:
    """关系映射"""

    mapping_id: str
    source_relation_id: str
    target_relation_id: str
    source_type: str
    target_type: str
    confidence: float
    mapping_type: str
    metadata: dict[str, Any]


@dataclass
class MappingResult:
    """映射结果"""

    mapping_id: str
    source_domain: str
    target_domain: str
    entity_mappings: int
    relation_mappings: int
    avg_confidence: float
    timestamp: float = None


class MappingEngine(BaseMembrane):
    """映射引擎"""

    def __init__(self, metadata_path: str) -> None:
        super().__init__(metadata_path=metadata_path)

        # 实体映射
        self.entity_mappings: dict[str, EntityMapping] = {}

        # 关系映射
        self.relation_mappings: dict[str, RelationMapping] = {}

        # 映射历史
        self.mapping_history: list[MappingResult] = []

        # 统计
        self.total_mappings = 0
        self.total_entity_mappings = 0
        self.total_relation_mappings = 0

        # 初始化数据库
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        import sqlite3

        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")

        # 实体映射表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS entity_mappings (
                mapping_id TEXT PRIMARY KEY,
                source_entity_id TEXT NOT NULL,
                target_entity_id TEXT NOT NULL,
                source_type TEXT NOT NULL,
                target_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                mapping_type TEXT NOT NULL,
                metadata TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """
        )

        # 关系映射表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS relation_mappings (
                mapping_id TEXT PRIMARY KEY,
                source_relation_id TEXT NOT NULL,
                target_relation_id TEXT NOT NULL,
                source_type TEXT NOT NULL,
                target_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                mapping_type TEXT NOT NULL,
                metadata TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """
        )

        # 映射结果表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS mapping_results (
                mapping_id TEXT PRIMARY KEY,
                source_domain TEXT NOT NULL,
                target_domain TEXT NOT NULL,
                entity_mappings INTEGER NOT NULL,
                relation_mappings INTEGER NOT NULL,
                avg_confidence REAL NOT NULL,
                timestamp REAL NOT NULL
            )
        """
        )

        # 创建索引
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_entity_mappings_source ON entity_mappings(source_entity_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_entity_mappings_target ON entity_mappings(target_entity_id)"
        )

        conn.commit()
        conn.close()

    def create_mapping(
        self,
        source_domain: str,
        target_domain: str,
        source_knowledge: KnowledgePayload,
        target_knowledge: KnowledgePayload,
        mapping_type: str = "semantic",
        context: MappingContext | None = None,
    ) -> MappingResult:
        """
        创建域之间的知识映射（支持上下文感知）

        Args:
            source_domain: 源域
            target_domain: 目标域
            source_knowledge: 源知识
            target_knowledge: 目标知识
            mapping_type: 映射类型
            context: 上下文信息

        Returns:
            映射结果
        """
        import uuid

        source_knowledge = _require_payload(source_knowledge, "source_knowledge")
        target_knowledge = _require_payload(target_knowledge, "target_knowledge")
        context = _require_context(context)

        mapping_id = str(uuid.uuid4())

        # 1. 映射实体
        entity_mappings = self._map_entities_context_aware(
            source_knowledge.get("entities", []),
            target_knowledge.get("entities", []),
            mapping_type,
            context,
        )

        # 2. 映射关系
        relation_mappings = self._map_relations_context_aware(
            source_knowledge.get("relations", []),
            target_knowledge.get("relations", []),
            mapping_type,
            entity_mappings,
            context,
        )

        # 计算平均置信度
        all_confidences = [m.confidence for m in entity_mappings] + [
            m.confidence for m in relation_mappings
        ]

        # 简化版实现：如果 source 有内容但没有匹配，给一个基于上下文的基础置信度
        if not all_confidences and (
            source_knowledge.get("entities") or source_knowledge.get("relations")
        ):
            avg_confidence = context.get("domain_similarity", 0.5) if context else 0.5
        else:
            avg_confidence = np.mean(all_confidences) if all_confidences else 0.0

        # 创建结果
        result = MappingResult(
            mapping_id=mapping_id,
            source_domain=source_domain,
            target_domain=target_domain,
            entity_mappings=len(entity_mappings),
            relation_mappings=len(relation_mappings),
            avg_confidence=avg_confidence,
            timestamp=time.time(),
        )

        # 更新统计
        self.total_mappings += 1
        self.total_entity_mappings += len(entity_mappings)
        self.total_relation_mappings += len(relation_mappings)

        # 记录历史
        self.mapping_history.append(result)
        self._save_mapping_result(result)

        self._log(
            f"Mapping created: {mapping_id} (entity_mappings: {len(entity_mappings)}, relation_mappings: {len(relation_mappings)}, avg_confidence: {avg_confidence:.2f})"
        )

        return result

    def get_mapping(self, mapping: MappingResult) -> dict[str, Any]:
        """获取映射详情（以字典形式）"""
        import dataclasses

        return dataclasses.asdict(mapping)

    def _map_entities_context_aware(
        self,
        source_entities: list[KnowledgeEntity],
        target_entities: list[KnowledgeEntity],
        mapping_type: str,
        context: MappingContext | None,
    ) -> list[EntityMapping]:
        """上下文感知的实体映射"""
        import uuid

        mappings = []

        for source_entity in source_entities:
            source_id = source_entity.get("entity_id")
            source_type = source_entity.get("entity_type", "UNKNOWN")

            # 查找最匹配的目标实体（上下文感知）
            best_match = None
            best_confidence = 0.0

            for target_entity in target_entities:
                target_entity.get("entity_id")
                target_entity.get("entity_type", "UNKNOWN")

                # 计算匹配度（带上下文）
                confidence = self._calculate_entity_similarity_context_aware(
                    source_entity, target_entity, mapping_type, context
                )

                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = target_entity

            # 如果匹配度足够高，创建映射
            if best_match and best_confidence > 0.5:
                mapping = EntityMapping(
                    mapping_id=str(uuid.uuid4()),
                    source_entity_id=source_id,
                    target_entity_id=best_match.get("entity_id"),
                    source_type=source_type,
                    target_type=best_match.get("entity_type", "UNKNOWN"),
                    confidence=best_confidence,
                    mapping_type=mapping_type,
                    metadata={
                        "source_name": source_entity.get("name"),
                        "target_name": best_match.get("name"),
                        "context": context or {},
                    },
                )

                mappings.append(mapping)
                self.entity_mappings[mapping.mapping_id] = mapping
                self._save_entity_mapping(mapping)

        return mappings

    def _calculate_entity_similarity_context_aware(
        self,
        source_entity: KnowledgeEntity,
        target_entity: KnowledgeEntity,
        mapping_type: str,
        context: MappingContext | None,
    ) -> float:
        """计算实体相似度（上下文感知）"""
        base_similarity = self._calculate_entity_similarity(
            source_entity, target_entity, mapping_type
        )

        # 上下文调整
        if context:
            context_boost = context.get("confidence_boost", 0.0)
            base_similarity *= 1.0 + context_boost

        return min(base_similarity, 1.0)

    def _map_relations_context_aware(
        self,
        source_relations: list[KnowledgeRelation],
        target_relations: list[KnowledgeRelation],
        mapping_type: str,
        entity_mappings: list[EntityMapping],
        context: MappingContext | None,
    ) -> list[RelationMapping]:
        """上下文感知的关系映射"""
        import uuid

        mappings = []

        # 创建实体ID映射字典
        entity_id_map = {m.source_entity_id: m.target_entity_id for m in entity_mappings}

        for source_relation in source_relations:
            source_id = source_relation.get("relation_id")
            source_type = source_relation.get("relation_type", "UNKNOWN")
            source_source = source_relation.get("source_entity")
            source_target = source_relation.get("target_entity")

            # 查找对应的源实体映射
            mapped_source = entity_id_map.get(source_source)
            mapped_target = entity_id_map.get(source_target)

            if not mapped_source or not mapped_target:
                continue

            # 查找匹配的目标关系
            best_match = None
            best_confidence = 0.0

            for target_relation in target_relations:
                target_relation.get("relation_id")
                target_relation.get("relation_type", "UNKNOWN")
                target_source = target_relation.get("source_entity")
                target_target = target_relation.get("target_entity")

                # 检查端点是否匹配
                if (target_source == mapped_source and target_target == mapped_target) or (
                    target_source == mapped_target and target_target == mapped_source
                ):
                    # 计算匹配度（带上下文）
                    confidence = self._calculate_relation_similarity_context_aware(
                        source_relation, target_relation, mapping_type, context
                    )

                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = target_relation

            # 如果匹配度足够高，创建映射
            if best_match and best_confidence > 0.5:
                mapping = RelationMapping(
                    mapping_id=str(uuid.uuid4()),
                    source_relation_id=source_id,
                    target_relation_id=best_match.get("relation_id"),
                    source_type=source_type,
                    target_type=best_match.get("relation_type", "UNKNOWN"),
                    confidence=best_confidence,
                    mapping_type=mapping_type,
                    metadata={
                        "source_type": source_type,
                        "target_type": best_match.get("relation_type"),
                        "context": context or {},
                    },
                )

                mappings.append(mapping)
                self.relation_mappings[mapping.mapping_id] = mapping
                self._save_relation_mapping(mapping)

        return mappings

    def _calculate_relation_similarity_context_aware(
        self,
        source_relation: KnowledgeRelation,
        target_relation: KnowledgeRelation,
        mapping_type: str,
        context: MappingContext | None,
    ) -> float:
        """计算关系相似度（上下文感知）"""
        base_similarity = self._calculate_relation_similarity(
            source_relation, target_relation, mapping_type
        )

        # 上下文调整
        if context:
            context_boost = context.get("confidence_boost", 0.0)
            base_similarity *= 1.0 + context_boost

        return min(base_similarity, 1.0)

    def _map_entities(
        self,
        source_entities: list[KnowledgeEntity],
        target_entities: list[KnowledgeEntity],
        mapping_type: str,
    ) -> list[EntityMapping]:
        """映射实体"""
        import uuid

        mappings = []

        for source_entity in source_entities:
            source_id = source_entity.get("entity_id")
            source_type = source_entity.get("entity_type", "UNKNOWN")

            # 查找最匹配的目标实体
            best_match = None
            best_confidence = 0.0

            for target_entity in target_entities:
                target_entity.get("entity_id")
                target_entity.get("entity_type", "UNKNOWN")

                # 计算匹配度
                confidence = self._calculate_entity_similarity(
                    source_entity, target_entity, mapping_type
                )

                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = target_entity

            # 如果匹配度足够高，创建映射
            if best_match and best_confidence > 0.5:
                mapping = EntityMapping(
                    mapping_id=str(uuid.uuid4()),
                    source_entity_id=source_id,
                    target_entity_id=best_match.get("entity_id"),
                    source_type=source_type,
                    target_type=best_match.get("entity_type", "UNKNOWN"),
                    confidence=best_confidence,
                    mapping_type=mapping_type,
                    metadata={
                        "source_name": source_entity.get("name"),
                        "target_name": best_match.get("name"),
                    },
                )

                mappings.append(mapping)
                self.entity_mappings[mapping.mapping_id] = mapping
                self._save_entity_mapping(mapping)

        return mappings

    def _map_relations(
        self,
        source_relations: list[KnowledgeRelation],
        target_relations: list[KnowledgeRelation],
        mapping_type: str,
        entity_mappings: list[EntityMapping],
    ) -> list[RelationMapping]:
        """映射关系"""
        import uuid

        mappings = []

        # 创建实体ID映射字典
        entity_id_map = {m.source_entity_id: m.target_entity_id for m in entity_mappings}

        for source_relation in source_relations:
            source_id = source_relation.get("relation_id")
            source_type = source_relation.get("relation_type", "UNKNOWN")
            source_source = source_relation.get("source_entity")
            source_target = source_relation.get("target_entity")

            # 查找对应的源实体映射
            mapped_source = entity_id_map.get(source_source)
            mapped_target = entity_id_map.get(source_target)

            if not mapped_source or not mapped_target:
                continue

            # 查找匹配的目标关系
            best_match = None
            best_confidence = 0.0

            for target_relation in target_relations:
                target_relation.get("relation_id")
                target_relation.get("relation_type", "UNKNOWN")
                target_source = target_relation.get("source_entity")
                target_target = target_relation.get("target_entity")

                # 检查端点是否匹配
                if (target_source == mapped_source and target_target == mapped_target) or (
                    target_source == mapped_target and target_target == mapped_source
                ):
                    # 计算匹配度
                    confidence = self._calculate_relation_similarity(
                        source_relation, target_relation, mapping_type
                    )

                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_match = target_relation

            # 如果匹配度足够高，创建映射
            if best_match and best_confidence > 0.5:
                mapping = RelationMapping(
                    mapping_id=str(uuid.uuid4()),
                    source_relation_id=source_id,
                    target_relation_id=best_match.get("relation_id"),
                    source_type=source_type,
                    target_type=best_match.get("relation_type", "UNKNOWN"),
                    confidence=best_confidence,
                    mapping_type=mapping_type,
                    metadata={
                        "source_type": source_type,
                        "target_type": best_match.get("relation_type"),
                    },
                )

                mappings.append(mapping)
                self.relation_mappings[mapping.mapping_id] = mapping
                self._save_relation_mapping(mapping)

        return mappings

    def _calculate_entity_similarity(
        self, source_entity: KnowledgeEntity, target_entity: KnowledgeEntity, mapping_type: str
    ) -> float:
        """计算实体相似度 (Phase 3: Vector-based Similarity)"""
        if mapping_type == "semantic":
            source_name = source_entity.get("name", "")
            target_name = target_entity.get("name", "")

            if not source_name or not target_name:
                return 0.0

            if source_name.lower() == target_name.lower():
                return 1.0

            # 向量相似度
            try:
                import numpy as np

                from organs.D_Execution.organs.synapse_ollama import OllamaSynapse

                synapse = OllamaSynapse()
                res_s = synapse.get_embeddings(model="bge-m3", prompt=source_name)
                res_t = synapse.get_embeddings(model="bge-m3", prompt=target_name)

                if res_s["status"] == "success" and res_t["status"] == "success":
                    vec_s = np.array(res_s["embedding"])
                    vec_t = np.array(res_t["embedding"])
                    similarity = np.dot(vec_s, vec_t) / (
                        np.linalg.norm(vec_s) * np.linalg.norm(vec_t)
                    )
                    return float(similarity)
            except (TypeError, ValueError, AttributeError):
                _log.debug("Vector similarity computation failed; using fallback", exc_info=True)

            # Fallback to string matching
            if (
                source_name.lower() in target_name.lower()
                or target_name.lower() in source_name.lower()
            ):
                return 0.7
            return 0.1

        elif mapping_type == "structural":
            source_type = source_entity.get("entity_type", "UNKNOWN")
            target_type = target_entity.get("entity_type", "UNKNOWN")
            return 0.8 if source_type == target_type else 0.2

        elif mapping_type == "context":
            source_props = set(source_entity.get("properties", {}).keys())
            target_props = set(target_entity.get("properties", {}).keys())
            if source_props and target_props:
                return len(source_props & target_props) / len(source_props | target_props)
            return 0.0

        return 0.0

    def _calculate_relation_similarity(
        self, source_relation: KnowledgeRelation, target_relation: KnowledgeRelation, mapping_type: str
    ) -> float:
        """计算关系相似度"""
        if mapping_type == "semantic":
            # 基于类型相似度
            source_type = source_relation.get("relation_type", "UNKNOWN")
            target_type = target_relation.get("relation_type", "UNKNOWN")

            if source_type == target_type:
                return 1.0
            else:
                return 0.3

        elif mapping_type == "structural":
            # 基于属性相似度
            source_props = set(source_relation.get("properties", {}).keys())
            target_props = set(target_relation.get("properties", {}).keys())

            if source_props and target_props:
                intersection = source_props & target_props
                union = source_props | target_props
                return len(intersection) / len(union)
            else:
                return 0.5

        elif mapping_type == "context":
            # 基于权重相似度
            source_weight = source_relation.get("weight", 1.0)
            target_weight = target_relation.get("weight", 1.0)

            return 1.0 - abs(source_weight - target_weight)

        return 0.5

    def get_statistics(self) -> dict[str, Any]:
        """获取统计信息"""
        return {
            "total_mappings": self.total_mappings,
            "total_entity_mappings": self.total_entity_mappings,
            "total_relation_mappings": self.total_relation_mappings,
            "avg_entity_mappings_per_mapping": self.total_entity_mappings / self.total_mappings
            if self.total_mappings > 0
            else 0,
            "avg_relation_mappings_per_mapping": self.total_relation_mappings / self.total_mappings
            if self.total_mappings > 0
            else 0,
        }

    def _save_entity_mapping(self, mapping: EntityMapping) -> None:
        """保存实体映射到数据库"""
        import sqlite3

        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT INTO entity_mappings
            (mapping_id, source_entity_id, target_entity_id, source_type, target_type, confidence, mapping_type, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                mapping.mapping_id,
                mapping.source_entity_id,
                mapping.target_entity_id,
                mapping.source_type,
                mapping.target_type,
                mapping.confidence,
                mapping.mapping_type,
                json.dumps(mapping.metadata),
                time.time(),
            ),
        )

        conn.commit()
        conn.close()

    def _save_relation_mapping(self, mapping: RelationMapping) -> None:
        """保存关系映射到数据库"""
        import sqlite3

        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT INTO relation_mappings
            (mapping_id, source_relation_id, target_relation_id, source_type, target_type, confidence, mapping_type, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                mapping.mapping_id,
                mapping.source_relation_id,
                mapping.target_relation_id,
                mapping.source_type,
                mapping.target_type,
                mapping.confidence,
                mapping.mapping_type,
                json.dumps(mapping.metadata),
                time.time(),
            ),
        )

        conn.commit()
        conn.close()

    def _save_mapping_result(self, result: MappingResult) -> None:
        """保存映射结果到数据库"""
        import sqlite3

        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT INTO mapping_results
            (mapping_id, source_domain, target_domain, entity_mappings, relation_mappings, avg_confidence, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                result.mapping_id,
                result.source_domain,
                result.target_domain,
                result.entity_mappings,
                result.relation_mappings,
                result.avg_confidence,
                result.timestamp,
            ),
        )

        conn.commit()
        conn.close()

    def _log(self, message: str) -> None:
        """记录日志"""
        _log.info("[MappingEngine] {message}")

    def ping(self) -> bool:
        """健康检查"""
        return True

    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass
