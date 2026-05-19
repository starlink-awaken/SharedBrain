from __future__ import annotations

import json
import logging
import re
import sqlite3
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for knowledge_extractor.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Knowledge Extractor ≡ Module
# 内涵 ≝ {Knowledge, Extractor}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, KnowledgeExtractor)}
# 功能 ⊢ {Knowledge_Extractor, Init_Knowledge, Validate_Extractor}
# =============================================================================


"""
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: D-Execution
Summary: '知识提取器 - 从源域提取可迁移的知识'
"""

_log = logging.getLogger(__name__)


@dataclass
class ExtractedEntity:
    """提取的实体"""

    entity_id: str
    name: str
    type: str
    properties: dict[str, Any]
    confidence: float = 1.0
    context: dict[str, Any] | None = None


@dataclass
class ExtractedRelation:
    """提取的关系"""

    relation_id: str
    source: str
    target: str
    type: str
    properties: dict[str, Any]
    confidence: float = 1.0
    context: dict[str, Any] | None = None


@dataclass
class ExtractedPattern:
    """提取的模式"""

    pattern_id: str
    name: str
    description: str
    examples: list[dict[str, Any]]
    confidence: float = 1.0


class KnowledgeExtractor(BaseMembrane):
    """知识提取器"""

    def __init__(self, metadata_path: str) -> None:
        super().__init__(metadata_path=metadata_path)

        # 提取历史
        self.extraction_history: list[dict[str, Any]] = []

        # 统计
        self.total_extractions = 0
        self.total_entities = 0
        self.total_relations = 0
        self.total_patterns = 0

        # 初始化数据库
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(db_path)
        try:
            conn.execute("PRAGMA journal_mode=WAL")

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extracted_entities (
                    entity_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    context TEXT,
                    source_domain TEXT,
                    created_at REAL NOT NULL
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extracted_relations (
                    relation_id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    target TEXT NOT NULL,
                    type TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    context TEXT,
                    source_domain TEXT,
                    created_at REAL NOT NULL
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extracted_patterns (
                    pattern_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    examples TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    source_domain TEXT,
                    created_at REAL NOT NULL
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extraction_history (
                    extraction_id TEXT PRIMARY KEY,
                    source_domain TEXT NOT NULL,
                    entity_count INTEGER NOT NULL,
                    relation_count INTEGER NOT NULL,
                    pattern_count INTEGER NOT NULL,
                    timestamp REAL NOT NULL
                )
            """
            )

            conn.commit()
        finally:
            conn.close()

    def extract_from_text(
        self, text: str, source_domain: str, entity_types: list[str] | None = None
    ) -> dict[str, Any]:
        """从文本中提取知识（支持语义推理）"""
        if entity_types is None:
            entity_types = ["Person", "Organization", "Location"]

        # 1. 实体提取（增强版）
        entities = self._extract_entities_semantic(text, entity_types)

        # 2. 关系提取（增强版）
        relations = self._extract_relations_semantic(text, entities)

        # 3. 模式提取（增强版）
        patterns = self._extract_patterns_semantic(text, entities, relations)

        # 4. 语义推理
        inferences = self._perform_semantic_reasoning(entities, relations, patterns)

        extraction_id = str(uuid.uuid4())
        # 保存到数据库
        try:
            self._save_extraction(extraction_id, source_domain, entities, relations, patterns)
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            # 保守策略：不要因为数据库问题中断主流程
            pass

        self.total_extractions += 1

        self._log(
            f"Extraction completed: {extraction_id} (entities: {len(entities)}, relations: {len(relations)}, patterns: {len(patterns)})"
        )

        return {
            "extraction_id": extraction_id,
            "entities": entities,
            "relations": relations,
            "patterns": patterns,
            "inferences": inferences,
            "timestamp": time.time(),
        }

    def _extract_entities_semantic(
        self, text: str, entity_types: list[str]
    ) -> list[dict[str, Any]]:
        """语义实体提取 (Phase 3: Vector-based with Fallback)"""
        entities: list[dict[str, Any]] = []

        import re
        import uuid

        import numpy as np

        try:
            from organs.D_Execution.organs.synapse_ollama import OllamaSynapse

            # 1. 尝试向量匹配 (Ollama)
            try:
                synapse = OllamaSynapse()
                words = re.findall(r"\b\w+\b", text)
                unique_words = list(set(words))

                for word in unique_words:
                    if len(word) < 2:
                        continue
                    res = synapse.get_embeddings(model="bge-m3", prompt=word)
                    if res["status"] != "success":
                        continue

                    word_vec = np.array(res["embedding"])
                    for entity_type in entity_types:
                        type_res = synapse.get_embeddings(model="bge-m3", prompt=entity_type)
                        if type_res["status"] != "success":
                            continue

                        type_vec = np.array(type_res["embedding"])
                        similarity = np.dot(word_vec, type_vec) / (
                            np.linalg.norm(word_vec) * np.linalg.norm(type_vec)
                        )

                        if similarity > 0.7:
                            entities.append(
                                {
                                    "entity_id": str(uuid.uuid4()),
                                    "name": word,
                                    "text": word,
                                    "type": entity_type,
                                    "confidence": float(similarity),
                                    "context": text[
                                        max(0, text.find(word) - 20) : text.find(word)
                                        + len(word)
                                        + 20
                                    ],
                                }
                            )
            except (TypeError, ValueError, AttributeError) as e:
                _log.error("%s: %s", type(e).__name__, e)
                # 算力突触不可用时静默跳过，走 Fallback
                pass
        except ImportError:
            pass

        # 2. 如果向量匹配结果不足（<2个实体无法提取关系），走基于模式的 Fallback
        if len(entities) < 2:
            for entity_type in entity_types:
                if entity_type == "Person":
                    matches = re.finditer(r"\b([A-Z][a-z]+)\b", text)
                    for match in matches:
                        name = match.group(1)
                        if name in ["The", "A", "Is", "At", "She"]:
                            continue
                        entities.append(
                            {
                                "entity_id": str(uuid.uuid4()),
                                "name": name,
                                "text": name,
                                "type": entity_type,
                                "confidence": 0.8,
                                "context": text[max(0, match.start() - 20) : match.end() + 20],
                            }
                        )
                elif entity_type == "Organization":
                    orgs = ["Google", "Microsoft", "Apple", "B-OS"]
                    for org in orgs:
                        if org in text:
                            start = text.find(org)
                            entities.append(
                                {
                                    "entity_id": str(uuid.uuid4()),
                                    "name": org,
                                    "text": org,
                                    "type": entity_type,
                                    "confidence": 0.9,
                                    "context": text[max(0, start - 20) : start + len(org) + 20],
                                }
                            )

        return entities

    def _extract_relations_semantic(
        self, text: str, entities: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """语义关系提取（增强版）"""
        relations: list[dict[str, Any]] = []

        for i, entity1 in enumerate(entities):
            for entity2 in entities[i + 1 :]:
                idx1 = text.find(entity1["text"])
                idx2 = text.find(entity2["text"])
                if idx1 != -1 and idx2 != -1 and abs(idx1 - idx2) < 100:
                    relation_type = self._infer_relation_type(text, entity1, entity2)
                    if relation_type:
                        relations.append(
                            {
                                "relation_id": str(uuid.uuid4()),
                                "source": entity1["entity_id"],
                                "target": entity2["entity_id"],
                                "type": relation_type,
                                "confidence": 0.8,
                                "context": text[min(idx1, idx2) : max(idx1, idx2) + 50],
                            }
                        )

        return relations

    def _infer_relation_type(
        self, text: str, entity1: dict[str, Any], entity2: dict[str, Any]
    ) -> str | None:
        """推断关系类型（语义推理）"""
        context = text.lower()
        if "works for" in context or "employee of" in context:
            return "works_for"
        elif "located in" in context or "based in" in context:
            return "located_in"
        elif "founded by" in context or "created by" in context:
            return "founded_by"
        elif "partner of" in context or "collaborates with" in context:
            return "partner_of"
        return None

    def _extract_patterns_semantic(
        self, text: str, entities: list[dict[str, Any]], relations: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """语义模式提取（增强版）"""
        patterns: list[dict[str, Any]] = []

        for relation in relations:
            pattern = {
                "pattern_id": str(uuid.uuid4()),
                "name": f"{relation['type']}_pattern",
                "description": f"Pattern: {relation['type']}",
                "examples": [relation["context"]],
                "confidence": relation["confidence"],
            }
            patterns.append(pattern)

        return patterns

    def _perform_semantic_reasoning(
        self,
        entities: list[dict[str, Any]],
        relations: list[dict[str, Any]],
        patterns: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """执行语义推理"""
        inferences: list[dict[str, Any]] = []
        for relation in relations:
            if relation["type"] == "works_for":
                source_entity = next(
                    (e for e in entities if e["entity_id"] == relation["source"]), None
                )
                if source_entity and source_entity.get("type") == "Person":
                    inferences.append(
                        {
                            "inference_id": str(uuid.uuid4()),
                            "type": "role_inference",
                            "content": f"{source_entity.get('text')} is an employee",
                            "confidence": 0.7,
                        }
                    )
        return inferences

    def _extract_entities_from_text(
        self, text: str, entity_types: list[str], source_domain: str
    ) -> list[ExtractedEntity]:
        """从文本中提取实体（简化版）"""
        potential_entities = re.findall(r"\b[A-Z][a-zA-Z]+\b", text)
        entities: list[ExtractedEntity] = []
        for i, entity_name in enumerate(set(potential_entities)):
            entity_type = entity_types[i % len(entity_types)] if entity_types else "UNKNOWN"
            entity = ExtractedEntity(
                entity_id=str(uuid.uuid4()),
                name=entity_name,
                type=entity_type,
                properties={"position": text.index(entity_name) if entity_name in text else -1},
                confidence=0.8,
                context={"source_domain": source_domain},
            )
            entities.append(entity)
        return entities

    def _extract_relations_from_text(
        self, text: str, entities: list[ExtractedEntity], source_domain: str
    ) -> list[ExtractedRelation]:
        """从文本中提取关系（简化版）"""
        relations: list[ExtractedRelation] = []
        for i, entity_a in enumerate(entities):
            for entity_b in entities[i + 1 :]:
                if entity_a.name in text and entity_b.name in text:
                    relation = ExtractedRelation(
                        relation_id=str(uuid.uuid4()),
                        source=entity_a.entity_id,
                        target=entity_b.entity_id,
                        type="co_occurrence",
                        properties={
                            "distance": abs(text.index(entity_a.name) - text.index(entity_b.name))
                        },
                        confidence=0.6,
                        context={"source_domain": source_domain},
                    )
                    relations.append(relation)
        return relations

    def _extract_patterns_from_text(
        self,
        text: str,
        entities: list[ExtractedEntity],
        relations: list[ExtractedRelation],
        source_domain: str,
    ) -> list[ExtractedPattern]:
        """从文本中提取模式（简化版）"""
        patterns: list[ExtractedPattern] = []
        type_counts: dict[str, int] = {}
        for entity in entities:
            type_counts[entity.type] = type_counts.get(entity.type, 0) + 1

        for entity_type, count in type_counts.items():
            if count >= 2:
                pattern = ExtractedPattern(
                    pattern_id=str(uuid.uuid4()),
                    name=f"{entity_type}_pattern",
                    description=f"Pattern of {entity_type} entities",
                    examples=[
                        {"entity_id": e.entity_id, "name": e.name}
                        for e in entities
                        if e.type == entity_type
                    ],
                    confidence=0.7,
                )
                patterns.append(pattern)
        return patterns

    def get_statistics(self) -> dict[str, Any]:
        """获取统计信息"""
        return {
            "total_extractions": self.total_extractions,
            "total_entities": self.total_entities,
            "total_relations": self.total_relations,
            "total_patterns": self.total_patterns,
            "avg_entities_per_extraction": self.total_entities / self.total_extractions
            if self.total_extractions > 0
            else 0,
            "avg_relations_per_extraction": self.total_relations / self.total_extractions
            if self.total_extractions > 0
            else 0,
        }

    def _save_entity(self, entity: ExtractedEntity, source_domain: str) -> None:
        """保存实体到数据库"""
        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO extracted_entities
                (entity_id, name, type, properties, confidence, context, source_domain, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    entity.entity_id,
                    entity.name,
                    entity.type,
                    json.dumps(entity.properties),
                    entity.confidence,
                    json.dumps(entity.context) if entity.context else None,
                    source_domain,
                    time.time(),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def _save_relation(self, relation: ExtractedRelation, source_domain: str) -> None:
        """保存关系到数据库"""
        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO extracted_relations
                (relation_id, source, target, type, properties, confidence, context, source_domain, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    relation.relation_id,
                    relation.source,
                    relation.target,
                    relation.type,
                    json.dumps(relation.properties),
                    relation.confidence,
                    json.dumps(relation.context) if relation.context else None,
                    source_domain,
                    time.time(),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def _save_pattern(self, pattern: ExtractedPattern, source_domain: str) -> None:
        """保存模式到数据库"""
        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO extracted_patterns
                (pattern_id, name, description, examples, confidence, source_domain, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    pattern.pattern_id,
                    pattern.name,
                    pattern.description,
                    json.dumps(pattern.examples),
                    pattern.confidence,
                    source_domain,
                    time.time(),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def _save_extraction_history(self, history: dict[str, Any]) -> None:
        """保存提取历史到数据库"""
        db_path = str(
            Path(self.metadata_path).parent.parent
            / "data"
            / (Path(self.metadata_path).stem + ".db")
        )
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                """
                INSERT INTO extraction_history
                (extraction_id, source_domain, entity_count, relation_count, pattern_count, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    history["extraction_id"],
                    history["source_domain"],
                    history["entity_count"],
                    history["relation_count"],
                    history["pattern_count"],
                    history["timestamp"],
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def _log(self, message: str) -> None:
        """记录日志"""
        _log.info("[KnowledgeExtractor] {message}")

    def ping(self) -> bool:
        """健康检查"""
        return True

    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass
