from __future__ import annotations

"""
---
Type: Engine
Status: BETA
Version: 2.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Layer: L3
Constraint: "[!!] FULL_VECTOR_SEMANTIC_SEARCH"
Summary: '向量索引器 (VectorIndexer) v2.0：支持全量 bge-m3 索引与余弦相似度语义检索。'
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Vector Indexer ≡ Module
# 内涵 ≝ {Vector, Indexer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, VectorIndexer)}
# 功能 ⊢ {Vector_Indexer, Init_Vector, Validate_Indexer}
# =============================================================================
import hashlib
import json
import logging
import math
import os
import sqlite3

import requests

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)


class VectorIndexer:
    def __init__(self, hifi_path: str = "support/docs/full_system.hifi.json"):
        self.hifi_path = hifi_path
        self.db_path = str(ProjectPaths.get_db_path("memory", "semantic_index.db"))
        self.ollama_url = "http://127.0.0.1:11434/api/embeddings"
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS node_vectors (
                node_id TEXT PRIMARY KEY,
                content_hash TEXT,
                vector BLOB,
                summary TEXT
            )
        """
        )
        conn.commit()
        conn.close()

    def get_embedding(self, text: str) -> list[float]:
        """通过 Ollama 获取向量 (实事求是：真调用，不模拟)。

        Args:
            text: 待向量化的文本。

        Returns:
            浮点数向量列表。
        """
        try:
            response = requests.post(
                self.ollama_url, json={"model": "bge-m3", "prompt": text}, timeout=10
            )
            return response.json().get("embedding", [])
        except (OSError, ValueError):
            _log.info("⚠️ [Indexer] Embedding failed: {e}")
            return []

    def sync_index(self, limit: int = 5000):
        """全量同步全域图谱到向量库。

        Args:
            limit: 本次运行处理的最大节点数。
        """
        _log.info("📑 [Indexer] 正在同步全域语义图谱 (Limit: {limit})...")

        if not os.path.exists(self.hifi_path):
            _log.info("⚠️ [Indexer] Source graph missing: {self.hifi_path}")
            return

        with open(self.hifi_path, encoding="utf-8") as f:
            graph = json.load(f)

        nodes = graph.get("nodes", {})
        conn = sqlite3.connect(self.db_path)

        indexed_count = 0
        for node_id, data in nodes.items():
            if indexed_count >= limit:
                break

            # 跳过无意义的小文件
            if not data.get("summary") and data.get("type") == "File":
                continue

            content = f"{node_id} {data.get('summary', '')}"
            content_hash = hashlib.md5(content.encode()).hexdigest()

            cursor = conn.execute(
                "SELECT content_hash FROM node_vectors WHERE node_id = ?", (node_id,)
            )
            row = cursor.fetchone()

            if row and row[0] == content_hash:
                continue

            vector = self.get_embedding(content)
            if vector:
                conn.execute(
                    "INSERT OR REPLACE INTO node_vectors (node_id, content_hash, vector, summary) VALUES (?, ?, ?, ?)",
                    (node_id, content_hash, json.dumps(vector), data.get("summary", "")),
                )
                indexed_count += 1
                if indexed_count % 20 == 0:
                    conn.commit()
                    _log.info("  ⚡️ 物理同步中: {indexed_count} 节点已特征化...")

        conn.commit()
        conn.close()
        _log.info("✅ [Indexer] 同步完成。总计处理节点: {indexed_count}")

    def search(self, query: str, top_k: int = 5) -> list[tuple[str, float, str]]:
        """语义搜索最相关的节点。

        Args:
            query: 搜索查询提示词。
            top_k: 返回的最相关节点数量。

        Returns:
            包含 (node_id, score, summary) 的列表。
        """
        query_vector = self.get_embedding(query)
        if not query_vector:
            return []

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute("SELECT node_id, vector, summary FROM node_vectors")

        results = []
        for row in cursor:
            try:
                node_vector = json.loads(row["vector"])
                score = self.cosine_similarity(query_vector, node_vector)
                results.append((row["node_id"], score, row["summary"]))
            except (json.JSONDecodeError, ValueError, KeyError, AttributeError):
                continue

        conn.close()

        # 按分数降序排列
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    @staticmethod
    def cosine_similarity(v1: list[float], v2: list[float]) -> float:
        """计算两个向量之间的余弦相似度。

        Args:
            v1: 第一个向量。
            v2: 第二个向量。

        Returns:
            相似度分数 (0.0 - 1.0)。
        """
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(v1, v2, strict=False))
        magnitude1 = math.sqrt(sum(a * a for a in v1))
        magnitude2 = math.sqrt(sum(b * b for b in v2))

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)


if __name__ == "__main__":
    indexer = VectorIndexer()
    indexer.sync_index()
