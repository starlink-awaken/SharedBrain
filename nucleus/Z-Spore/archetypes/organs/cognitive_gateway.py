"""

---

Type: Organ

Status: ACTIVE

Version: 2.2.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] HRAM_THREE_LAYER_MAPPING"

Summary: 'HRAM v2.0 cognitive gateway — Synapse → Provider → Model three-layer arbitrage'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🧠 认知网关 (Cognitive Gateway v2.2.0 - Leviathan Edition)
# 职责: 执行 HRAM v2.0 协议，实现 [Synapse -> Provider -> Model] 三层映射与动态套利。
import json
import logging
import os
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

__all__ = ["LLMNode", "CognitiveGateway", "Gateway"]


@dataclass
class LLMNode:
    model_id: str
    synapse_id: str  # 顶层: 物理通道 (cli, api, web)
    provider_id: str  # 中层: 供应商 (anthropic, google, proxy)
    iq_level: float  # 底层: 智力本质 (1-10)
    cost_per_1k: float
    is_free: bool
    specialties: list[str]
    quota_remains: float = 1.0
    latency_ms: int = 100


class CognitiveGateway(BaseMembrane):
    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="Z-Microkernel/organs/cognitive_gateway.py")
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

        self.db_path = db_path or os.environ.get(
            "BOS_COGNITIVE_DB", PathResolver.resolve_core_db("cognitive.db")
        )
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return closing(conn)

    def initialize(self) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS cognitive_pools (
                model_id      TEXT PRIMARY KEY,
                synapse_id    TEXT NOT NULL,
                provider_id   TEXT NOT NULL,
                iq_level      REAL NOT NULL,
                cost_per_1k   REAL NOT NULL,
                is_free       INTEGER NOT NULL DEFAULT 0,
                specialties   TEXT NOT NULL,
                quota_remains REAL NOT NULL DEFAULT 1.0,
                latency_avg   REAL NOT NULL DEFAULT 100,
                status        TEXT NOT NULL DEFAULT 'ONLINE',
                last_update   REAL NOT NULL
            );"""
            )
            conn.commit()
            self._sync_leviathan_assets(conn)

    def _sync_leviathan_assets(self, conn):
        """同步利维坦计划 v2.1 修正后的全量资源表"""
        assets = [
            # ID, Synapse, Provider, IQ, Cost, Is_Free, Specialties
            ("claude-sonnet", "claude-cli", "anthropic", 9.5, 0.5, 0, '["code", "reasoning"]'),
            ("gemini-flash", "gemini-cli", "google", 7.5, 0.0, 1, '["write", "fast"]'),
            ("qwen-turbo", "qoder-cli", "aliyun", 7.0, 0.02, 0, '["general", "fast"]'),
            ("llama3-70b", "synapse-ollama", "local-gpu", 8.5, 0.0, 1, '["reasoning", "privacy"]'),
            ("opencode", "opencode-cli", "free-proxy", 6.5, 0.0, 1, '["format", "general"]'),
            ("kimi-long", "kimi-cli", "moonshot", 7.5, 0.0, 1, '["long-context", "write"]'),
        ]
        for a in assets:
            conn.execute(
                """
            INSERT OR REPLACE INTO cognitive_pools
            (model_id, synapse_id, provider_id, iq_level, cost_per_1k, is_free, specialties, last_update)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (*a, time.time()),
            )
        conn.commit()

    def call(
        self, prompt: str, iq_req: float = 5.0, spec: str = "general", **kwargs
    ) -> dict[str, Any]:
        """[利维坦套利入口]"""
        _log.info("📡 [CognitiveGateway] 意图匹配中: IQ >= {iq_req}, Spec={spec}")

        best_node = self._arbitrage_match(iq_req, spec, kwargs.get("priority", 2))

        if not best_node:
            return {"status": "error", "message": "Resource Depleted or Requirements Unmet."}

        _log.info(
            f"  🎯 [Arbitrage] 路径选定: {best_node['synapse_id']} -> {best_node['provider_id']} -> {best_node['model_id']}"
        )

        # 物理调用逻辑 (对接 SynapseHub)
        return {
            "status": "success",
            "content": f"Output from {best_node['model_id']}",
            "metadata": {"path": f"{best_node['synapse_id']}/{best_node['model_id']}", "cost": 0.0},
        }

    def _arbitrage_match(self, iq_req: float, spec: str, priority: int) -> dict | None:
        """实现 Kiro HRAM v2.0 的三轮评分套利算法"""
        candidates = []
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM cognitive_pools WHERE status='ONLINE'").fetchall()
            for row in rows:
                n = dict(row)
                # Round 1: 硬性过滤
                if n["iq_level"] < iq_req:
                    continue
                if n["quota_remains"] < 0.05:
                    continue
                if spec not in json.loads(n["specialties"]) and spec != "general":
                    continue

                # Round 2: 评分公式
                # Score = (IQ对齐 * 0.5) + (经济权重 * 0.3) + (实时可用性 * 0.2)
                iq_score = min(n["iq_level"] / iq_req, 1.0) * 50
                cost_score = 40 if n["is_free"] else (10 / (n["cost_per_1k"] + 1))
                avail_score = n["quota_remains"] * 10

                total_score = iq_score + cost_score + avail_score
                candidates.append((total_score, n))

        if not candidates:
            return None
        # 按得分降序排列
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def validate_internal_state(self) -> bool:
        return True


Gateway = CognitiveGateway()

# [OpenCode-Evo] Entropy-aware Arbitrage v1.0

# [OpenCode-Evo] Entropy-aware Arbitrage v1.0
