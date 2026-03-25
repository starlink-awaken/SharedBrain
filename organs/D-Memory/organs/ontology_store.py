"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Layer: L3
Summary: 'OntologyStore: Centralized registry for B-OS concepts and relationships.'
---
"""

from __future__ import annotations

import json
import logging
import sqlite3
from typing import Any, Dict, List, Optional

_log = logging.getLogger(__name__)

class OntologyStore:
    """
    [TRK-028] 本体存储 (OntologyStore)
    使用 SQLite + JSON1 存储系统概念 (Concepts) 和关系。
    """

    def __init__(self, db_path: str = None):
        if db_path is None:
            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
            self.db_path = str(PathResolver.resolve_db("memory", "ontology.db"))
        else:
            self.db_path = db_path
            
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """初始化数据库表。"""
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS concepts (
                    id TEXT PRIMARY KEY,
                    data JSON NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def register_concept(self, concept: Dict[str, Any]) -> bool:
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
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO concepts (id, data) VALUES (?, ?)",
                    (concept_id, json.dumps(concept))
                )
                conn.commit()
            _log.info("🧬 [OntologyStore] Registered concept: %s", concept_id)
            return True
        except sqlite3.Error as e:
            _log.error("❌ [OntologyStore] DB Error: %s", e)
            return False

    def get_concept(self, concept_id: str) -> Optional[Dict[str, Any]]:
        """获取指定 ID 的概念。"""
        try:
            with self._get_conn() as conn:
                row = conn.execute("SELECT data FROM concepts WHERE id = ?", (concept_id,)).fetchone()
                if row:
                    return json.loads(row["data"])
        except (sqlite3.Error, json.JSONDecodeError) as e:
            _log.error("❌ [OntologyStore] Error retrieving concept %s: %s", concept_id, e)
        return None

    def list_concepts(self) -> List[Dict[str, Any]]:
        """列出所有概念。"""
        try:
            with self._get_conn() as conn:
                rows = conn.execute("SELECT data FROM concepts").fetchall()
                return [json.loads(row["data"]) for row in rows]
        except (sqlite3.Error, json.JSONDecodeError) as e:
            _log.error("❌ [OntologyStore] Error listing concepts: %s", e)
            return []
