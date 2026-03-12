"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Vector Search ≡ Test
# 内涵 ≝ {Test, Vector, Search}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVectorSearch)}
# 功能 ⊢ {Test_Vector, Vector_Search, Search_Init}
# =============================================================================
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Spore/engine"))

from vector_indexer import VectorIndexer


class TestVectorSearch(unittest.TestCase):
    def setUp(self):
        self.test_db = tempfile.mktemp(suffix=".db", prefix="test_semantic_index_")
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

        # 预先注入一些测试向量
        conn = sqlite3.connect(self.test_db)
        conn.execute(
            "CREATE TABLE node_vectors (node_id TEXT PRIMARY KEY, content_hash TEXT, vector BLOB, summary TEXT)"
        )
        # 假设向量长度为 3
        conn.execute(
            "INSERT INTO node_vectors VALUES (?, ?, ?, ?)",
            ("node1", "h1", json.dumps([1.0, 0.0, 0.0]), "Architecture docs"),
        )
        conn.execute(
            "INSERT INTO node_vectors VALUES (?, ?, ?, ?)",
            ("node2", "h2", json.dumps([0.0, 1.0, 0.0]), "Economy logic"),
        )
        conn.execute(
            "INSERT INTO node_vectors VALUES (?, ?, ?, ?)",
            ("node3", "h3", json.dumps([0.9, 0.1, 0.0]), "System design"),
        )
        conn.commit()
        conn.close()

        self.indexer = VectorIndexer()
        self.indexer.db_path = self.test_db

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    @patch("vector_indexer.VectorIndexer.get_embedding")
    def test_search_similarity(self, mock_get_embedding):
        """测试余弦相似度搜索"""
        # 搜索与 node1 相似的内容 [1.0, 0.0, 0.0]
        mock_get_embedding.return_value = [1.0, 0.0, 0.0]

        results = self.indexer.search("architecture", top_k=2)

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0][0], "node1")
        self.assertEqual(results[1][0], "node3")  # 0.9 相似度

    def test_cosine_similarity_logic(self):
        """测试内部余弦相似度计算函数"""

        # 暂时手动调用内部方法（如果后续实现的话）
        # 或者直接验证 search 结果
        pass


if __name__ == "__main__":
    unittest.main()
