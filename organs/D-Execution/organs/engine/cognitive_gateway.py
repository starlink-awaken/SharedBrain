
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 3.0.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-19_cognitive_arbitrage_axiom.md
Layer: L3
Constraint: "[!!] HRAM_V3_REAL_CALL_ACTIVE"
---
"""
# 🧠 认知网关 (Cognitive Gateway v3.0.0)
# 职责: 执行 HRAM v3.0 协议，实现基于经验评分的动态套利与物理真实调用。

import os
import sqlite3
import sys
import time
from typing import Any

from base_membrane import BaseMembrane
from synapse_hub import Hub

# 注入 Spore 引擎组件 (Surgery 3: Cognitive Injection)
sys.path.insert(0, os.path.join(os.getcwd(), 'nucleus/Z-Spore/engine'))
try:
    from context_compressor import ContextCompressor
except ImportError:
    ContextCompressor = None


class CognitiveGateway(BaseMembrane):
    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/cognitive_gateway.py")
        self.db_path = db_path or os.environ.get("BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db")
        self._circuit_breakers = {} # tool_id -> last_fail_time

        # 初始化上下文压缩器 (Surgery 3)
        self._compressor = ContextCompressor() if ContextCompressor else None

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

    def call(self, prompt: str, iq_req: float = 5.0, spec: str = "general", seed_node_ids: list[str] | None = None, **kwargs) -> dict[str, Any]:
        """[利维坦真实调用入口]"""
        # 1. 动态套利匹配
        best_node = self._arbitrage_match(iq_req, spec)
        if not best_node:
            return {"status": "error", "message": "No suitable resource found or all nodes circuit-broken."}

        # 2. 上下文智力插管 (Surgery 3)
        if seed_node_ids and self._compressor:
            try:
                compressed_ctx = self._compressor.compress(seed_node_ids)
                prompt = f"{compressed_ctx}\n\nUSER_PROMPT: {prompt}"
                print(f"💉 [Injection] 成功为物理链路注入 {len(seed_node_ids)} 个图谱节点")
            except Exception as e:
                print(f"⚠️ [Injection] 上下文压缩失败: {e}")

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
                # 触发熔断逻辑 (简单版)
                self._circuit_breakers[tool_id] = time.time()
                return {"status": "error", "message": f"Synapse {tool_id} execution failed."}
        except Exception as e:
            self._circuit_breakers[tool_id] = time.time()
            return {"status": "error", "message": str(e)}

    def _arbitrage_match(self, iq_req: float, spec: str) -> dict | None:
        candidates = []
        now = time.time()
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM cognitive_pools WHERE status='ONLINE'").fetchall()
            for row in rows:
                n = dict(row)
                tool_id = n['synapse_id'].replace("synapse-", "")

                # 检查熔断 (冷却期 60s)
                if tool_id in self._circuit_breakers:
                    if now - self._circuit_breakers[tool_id] < 60: continue

                if n['iq_level'] < iq_req: continue

                # 算法: IQ对齐 + 免费优先 + 本地极高优先级
                is_local = 1 if "ollama" in tool_id else 0
                score = (min(n['iq_level'] / iq_req, 1.0) * 50) + (40 if n['is_free'] else 0) + (20 if is_local else 0)
                candidates.append((score, n))

        if not candidates: return None
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def validate_internal_state(self) -> bool: return True

Gateway = CognitiveGateway()
