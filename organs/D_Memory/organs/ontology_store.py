from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Layer: L3
Summary: 'OntologyStore: Centralized registry for B-OS concepts and relationships.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ontology Store ≡ Module
# 内涵 ≝ {Ontology, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, OntologyStore)}
# 功能 ⊢ {Ontology_Store, Init_Ontology, Validate_Store}
# =============================================================================



import json
import logging
from typing import Any

from organs.D_Memory.organs.storage_dal import SQLiteError, SQLiteRelationalProvider

_log = logging.getLogger(__name__)

class OntologyStore:
    """
    [TRK-028] 本体存储 (OntologyStore)
    使用 SQLite + JSON1 存储系统概念 (Concepts) 和关系。
    """

    def __init__(self, db_path: str | None = None) -> None:
        if db_path is None:
            from nucleus.Z_Microkernel.facades import get_path_resolver

            resolver = get_path_resolver()
            self.db_path = str(resolver.resolve_db("memory", "ontology.db"))
        else:
            self.db_path = db_path

        self._db = SQLiteRelationalProvider(self.db_path)
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库表。"""
        self._db.execute("""
            CREATE TABLE IF NOT EXISTS concepts (
                id TEXT PRIMARY KEY,
                data JSON NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def register_concept(self, concept: dict[str, Any]) -> bool:
        """
        注册一个本体概念。

        Args:
            concept: JSON-LD 格式的概念定义。必须包含 '@id'。
        """
        concept_id = concept.get("@id")
        if not concept_id:
            _log.error("❌ [OntologyStore] Concept missing '@id'")
            return False

        try:
            self._db.execute(
                "INSERT OR REPLACE INTO concepts (id, data) VALUES (?, ?)",
                (concept_id, json.dumps(concept)),
            )
            _log.info("🧬 [OntologyStore] Registered concept: %s", concept_id)
            return True
        except SQLiteError as e:
            _log.error("❌ [OntologyStore] DB Error: %s", e)
            return False

    def get_concept(self, concept_id: str) -> dict[str, Any] | None:
        """获取指定 ID 的概念。"""
        try:
            row = self._db.fetch_one("SELECT data FROM concepts WHERE id = ?", (concept_id,))
            if row:
                return json.loads(row["data"])
        except (SQLiteError, json.JSONDecodeError) as e:
            _log.error("❌ [OntologyStore] Error retrieving concept %s: %s", concept_id, e)
        return None

    def list_concepts(self) -> list[dict[str, Any]]:
        """列出所有概念。"""
        try:
            rows = self._db.fetch_all("SELECT data FROM concepts")
            return [json.loads(row["data"]) for row in rows]
        except (SQLiteError, json.JSONDecodeError) as e:
            _log.error("❌ [OntologyStore] Error listing concepts: %s", e)
            return []
