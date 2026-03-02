
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Engine
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Layer: L3
Constraint: "[!!] INCREMENTAL_VECTOR_INDEXING"
Summary: '向量索引器 (VectorIndexer)：将全域图谱转化为可供 Worker 快速读取的语义特征。'
---
"""
import hashlib
import json
import os
import sqlite3

import requests


class VectorIndexer:
    def __init__(self, hifi_path: str = "support/docs/full_system.hifi.json"):
        self.hifi_path = hifi_path
        self.db_path = "organs/D-Memory/data/semantic_index.db"
        self.ollama_url = "http://127.0.0.1:11434/api/embeddings"
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS node_vectors (
                node_id TEXT PRIMARY KEY,
                content_hash TEXT,
                vector BLOB,
                summary TEXT
            )
        """)
        conn.commit()
        conn.close()

    def get_embedding(self, text: str) -> list[float]:
        """通过 Ollama 获取向量 (实事求是：真调用，不模拟)"""
        try:
            response = requests.post(
                self.ollama_url,
                json={"model": "bge-m3", "prompt": text},
                timeout=10
            )
            return response.json().get("embedding", [])
        except Exception as e:
            print(f"⚠️ [Indexer] Embedding failed: {e}")
            return []

    def sync_index(self, limit: int = 50):
        """
        增量同步全域图谱到向量库 (逐步实施模式)

        Args:
            limit: 本次运行处理的最大节点数，防止算力/内存过载
        """
        print(f"📑 [Indexer] 正在对比图谱指纹，开始小规模增量索引 (Limit: {limit})...")

        if not os.path.exists(self.hifi_path):
            print(f"⚠️ [Indexer] Source graph missing: {self.hifi_path}")
            return

        # 内存友好型：仅在需要时读取
        with open(self.hifi_path, encoding='utf-8') as f:
            graph = json.load(f)

        nodes = graph.get("nodes", {})
        conn = sqlite3.connect(self.db_path)

        indexed_count = 0
        # 优先级：核心组件优先
        core_nodes = [nid for nid in nodes.keys() if "nucleus" in nid or "organs" in nid]
        other_nodes = [nid for nid in nodes.keys() if nid not in core_nodes]

        for node_id in core_nodes + other_nodes:
            if indexed_count >= limit:
                break

            data = nodes[node_id]
            # 跳过无意义的小文件
            if not data.get('summary') and data.get('type') == 'File':
                continue

            content = f"{node_id} {data.get('summary', '')}"
            content_hash = hashlib.md5(content.encode()).hexdigest()

            cursor = conn.execute("SELECT content_hash FROM node_vectors WHERE node_id = ?", (node_id,))
            row = cursor.fetchone()

            if row and row[0] == content_hash:
                continue

            # 执行物理特征提取
            vector = self.get_embedding(content)
            if vector:
                conn.execute(
                    "INSERT OR REPLACE INTO node_vectors (node_id, content_hash, vector, summary) VALUES (?, ?, ?, ?)",
                    (node_id, content_hash, json.dumps(vector), data.get('summary', ''))
                )
                indexed_count += 1
                if indexed_count % 5 == 0:
                    conn.commit()
                    print(f"  ⚡️ 内存检查点：已同步 {indexed_count} 个节点...")

        conn.commit()
        conn.close()
        print(f"✅ [Indexer] 本轮同步完成。处理节点: {indexed_count}")

if __name__ == "__main__":
    indexer = VectorIndexer()
    indexer.sync_index()
