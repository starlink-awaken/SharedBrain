"""
---
Type: Organ
Status: ACTIVE
Version: 4.0.0
Owner: '@Architect'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-19_cognitive_arbitrage_axiom.md
Layer: L3
Constraint: "[!!] HYBRID_COGNITIVE_RETRIEVAL"
Summary: '认知网关 (Cognitive Gateway) v4.0：支持混合检索（物理拓扑 + 语义向量），实现高精度智力插管。'
---
"""
import os
import sqlite3
import sys
import time
from typing import Any, List, Optional

from base_membrane import BaseMembrane
from synapse_hub import Hub

# 注入 Spore 引擎组件 (Surgery 3 & 6: Cognitive Injection)
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
sys.path.insert(0, os.path.join(BOS_ROOT, 'nucleus/Z-Spore/engine'))
try:
    from context_compressor import ContextCompressor
    from vector_indexer import VectorIndexer
except ImportError:
    ContextCompressor = None
    VectorIndexer = None


class CognitiveGateway(BaseMembrane):
    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/cognitive_gateway.py")
        self.db_path = db_path or os.environ.get("BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db")
        self._circuit_breakers = {} # tool_id -> last_fail_time

        # 初始化检索引擎
        self._compressor = ContextCompressor() if ContextCompressor else None
        self._indexer = VectorIndexer() if VectorIndexer else None

        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS cognitive_pools (
                model_id      TEXT PRIMARY KEY,
                synapse_id    TEXT NOT NULL,
                provider_id   TEXT NOT NULL,
                iq_level      REAL NOT NULL,
                cost_per_1k   REAL NOT NULL,
                is_free       INTEGER NOT NULL DEFAULT 0,
                specialties   TEXT NOT NULL,
                quota_remains REAL NOT NULL DEFAULT 1.0,
                status        TEXT NOT NULL DEFAULT 'ONLINE',
                last_update   REAL NOT NULL
            );""")
            conn.commit()

    def call(self, prompt: str, iq_req: float = 5.0, spec: str = "general", seed_node_ids: List[str] | None = None, **kwargs) -> dict[str, Any]:
        """[利维坦真实调用入口]"""
        # 1. 动态套利匹配
        best_node = self._arbitrage_match(iq_req, spec)
        if not best_node:
            return {"status": "error", "message": "No suitable resource found or all nodes circuit-broken."}

        # 2. 混合上下文智力插管 (Phase 2 Evolution)
        injected_context = self._hybrid_retrieval(prompt, seed_node_ids)
        if injected_context:
            prompt = f"{injected_context}\n\nUSER_PROMPT: {prompt}"

        tool_id = best_node['synapse_id'].replace("synapse-", "")
        print(f"🎯 [Arbitrage] 物理链路激活: {tool_id} -> {best_node['model_id']}")

        # 3. 物理委派
        params = {"prompt": prompt, "model": best_node['model_id']}
        action = "generate" if "ollama" in tool_id else "chat"

        try:
            start_t = time.time()
            res = Hub.call(tool_id, action, params)
            duration = (time.time() - start_t) * 1000

            if res['status'] == 'success':
                return {
                    "status": "success",
                    "content": res['data'],
                    "metadata": {
                        "node": best_node['model_id'],
                        "provider": best_node['provider_id'],
                        "duration_ms": duration
                    }
                }
            else:
                self._circuit_breakers[tool_id] = time.time()
                return {"status": "error", "message": f"Synapse {tool_id} execution failed."}
        except Exception as e:
            self._circuit_breakers[tool_id] = time.time()
            return {"status": "error", "message": str(e)}

    def _hybrid_retrieval(self, prompt: str, seed_node_ids: List[str] | None = None) -> Optional[str]:
        """执行物理拓扑与语义向量的混合检索"""
        if not self._compressor and not self._indexer:
            return None

        all_contexts = []
        
        # 1. 物理拓扑扩展 (L0 Context)
        if seed_node_ids and self._compressor:
            try:
                topo_ctx = self._compressor.compress(seed_node_ids, depth=1)
                all_contexts.append(topo_ctx)
                print(f"💉 [Hybrid] 注入拓扑上下文 (Seeds: {len(seed_node_ids)})")
            except Exception as e:
                print(f"⚠️ [Hybrid] 拓扑压缩失败: {e}")

        # 2. 语义向量搜索 (L1 Context)
        if self._indexer:
            try:
                # 针对 prompt 本身进行语义搜索
                search_results = self._indexer.search(prompt, top_k=3)
                if search_results:
                    semantic_seeds = [res[0] for res in search_results]
                    # 将搜索出的节点通过压缩器转化为文本格式
                    if self._compressor:
                        vector_ctx = self._compressor.compress(semantic_seeds, depth=0)
                        all_contexts.append(vector_ctx)
                        print(f"💉 [Hybrid] 注入语义上下文 (Top-K: {len(semantic_seeds)})")
            except Exception as e:
                print(f"⚠️ [Hybrid] 向量检索失败: {e}")

        if not all_contexts:
            return None
            
        return "\n\n".join(all_contexts)

    def _arbitrage_match(self, iq_req: float, spec: str) -> dict | None:
        candidates = []
        now = time.time()
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM cognitive_pools WHERE status='ONLINE'").fetchall()
            for row in rows:
                n = dict(row)
                tool_id = n['synapse_id'].replace("synapse-", "")

                if tool_id in self._circuit_breakers:
                    if now - self._circuit_breakers[tool_id] < 60: continue

                if n['iq_level'] < iq_req: continue

                is_local = 1 if "ollama" in tool_id else 0
                score = (min(n['iq_level'] / iq_req, 1.0) * 50) + (40 if n['is_free'] else 0) + (20 if is_local else 0)
                candidates.append((score, n))

        if not candidates: return None
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def validate_internal_state(self) -> bool: return True

Gateway = CognitiveGateway()
