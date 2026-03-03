"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Execution
Constraint: "[!!] KNOWLEDGE_EXTRACTOR"
Summary: '知识提取器 - 从源域提取可迁移的知识'
Tags:
- extraction
- mining
- patterns
- nlp
"""
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# 注入路径
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
)
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane


@dataclass
class ExtractedEntity:
    """提取的实体"""

    entity_id: str
    name: str
    type: str
    properties: dict[str, Any]
    confidence: float = 1.0
    context: dict[str, Any] = None


@dataclass
class ExtractedRelation:
    """提取的关系"""

    relation_id: str
    source: str
    target: str
    type: str
    properties: dict[str, Any]
    confidence: float = 1.0
    context: dict[str, Any] = None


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

    def __init__(self, metadata_path: str):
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

    def _init_db(self):
        """初始化数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")

        # 实体表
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

        # 关系表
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

        # 模式表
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

        # 提取历史表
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
        conn.close()

def extract_from_text(
        self, text: str, source_domain: str, entity_types: list[str] = None
    ) -> dict[str, Any]:
        """
        从文本中提取知识（支持语义推理）

        Args:
            text: 输入文本
            source_domain: 源域
            entity_types: 实体类型列表

        Returns:
            提取结果
        """
        import uuid

        extraction_id = str(uuid.uuid4())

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

        # 保存到数据库
        self._save_extraction(
            extraction_id, source_domain, entities, relations, patterns
        )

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
        """语义实体提取（增强版）"""
        entities = []

        # 简化版：基于规则的提取
        for entity_type in entity_types:
            if entity_type == "Person":
                # 提取人名
                import re
                matches = re.finditer(r"([A-Z][a-z]+ [A-Z][a-z]+)", text)
                for match in matches:
                    entities.append(
                        {
                            "entity_id": str(uuid.uuid4()),
                            "text": match.group(1),
                            "type": entity_type,
                            "confidence": 0.9,
                            "context": text[max(0, match.start() - 20) : match.end() + 20],
                        }
                    )
            elif entity_type == "Organization":
                # 提取组织名
                matches = re.finditer(r"([A-Z][a-z]+ (Inc|Corp|LLC|Company))", text)
                for match in matches:
                    entities.append(
                        {
                            "entity_id": str(uuid.uuid4()),
                            "text": match.group(1),
                            "type": entity_type,
                            "confidence": 0.85,
                            "context": text[max(0, match.start() - 20) : match.end() + 20],
                        }
                    )

        return entities

    def _extract_relations_semantic(
        self, text: str, entities: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """语义关系提取（增强版）"""
        relations = []

        # 简化版：基于实体的关系提取
        for i, entity1 in enumerate(entities):
            for entity2 in entities[i + 1 :]:
                # 检查实体是否在文本中相邻
                idx1 = text.find(entity1["text"])
                idx2 = text.find(entity2["text"])

                if idx1 != -1 and idx2 != -1 and abs(idx1 - idx2) < 100:
                    # 推断关系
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
    ) -> Optional[str]:
        """推断关系类型（语义推理）"""
        context = text.lower()

        # 基于关键词推断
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
        patterns = []

        # 提取三元组模式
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
        inferences = []

        # 简化版：基于传递关系的推理
        for relation in relations:
            if relation["type"] == "works_for":
                # 推断：如果 A works_for B，B 是 Organization
                source_entity = next(
                    (e for e in entities if e["entity_id"] == relation["source"]), None
                )
                if source_entity and source_entity["type"] == "Person":
                    inferences.append(
                        {
                            "inference_id": str(uuid.uuid4()),
                            "type": "role_inference",
                            "content": f"{source_entity['text']} is an employee",
                            "confidence": 0.7,
                        }
                    )

        return inferences

    def _extract_entities_from_text(
        self, text: str, entity_types: list[str], source_domain: str
    ) -> list[ExtractedEntity]:
        """从文本中提取实体（简化版）"""
        import re
        import uuid

        entities = []

        # 简化的实体提取：提取大写单词
        potential_entities = re.findall(r"\b[A-Z][a-zA-Z]+\b", text)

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
        import uuid

        relations = []

        # 简化的关系提取：基于实体共现
        entity_names = [e.name for e in entities]

        for i, entity_a in enumerate(entities):
            for entity_b in entities[i + 1 :]:
                # 检查是否在同一个句子中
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
        import uuid

        patterns = []

        # 简化的模式提取：基于实体类型分布
        type_counts = {}
        for entity in entities:
            if entity.type in type_counts:
                type_counts[entity.type] += 1
            else:
                type_counts[entity.type] = 1

        for entity_type, count in type_counts.items():
            if count >= 2:  # 至少出现2次才算模式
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

    def _save_entity(self, entity: ExtractedEntity, source_domain: str):
        """保存实体到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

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
        conn.close()

    def _save_relation(self, relation: ExtractedRelation, source_domain: str):
        """保存关系到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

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
        conn.close()

    def _save_pattern(self, pattern: ExtractedPattern, source_domain: str):
        """保存模式到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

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
        conn.close()

    def _save_extraction_history(self, history: dict[str, Any]):
        """保存提取历史到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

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
        conn.close()

    def _log(self, message: str):
        """记录日志"""
        print(f"[KnowledgeExtractor] {message}")

    def ping(self) -> bool:
        """健康检查"""
        return True

    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass
