"""

---

Type: Organ

Status: ACTIVE

Version: 1.1.0

Owner: '@Claude-Code'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] HOLO_MEMORY_DUAL_STORE"

Summary: 'WM/LTM dual-store memory with Ebbinghaus decay GC and consolidation protocol'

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
# 🧠 多模态记忆聚合与遗忘模型 (Holo-Memory)
# 职责: 执行《Holo-Memory Protocol v1.0》的 WM/LTM 分级存储与 GC 遗忘机制。
import collections
import json
import logging
import math
import os
import sqlite3
import time
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Spore.init.paths import ProjectPaths

_log = logging.getLogger(__name__)

__all__ = ["MNode", "HoloMemory"]
# 必须继承基础物理沙盒膜

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class MNode:
    key: str
    value: str  # 内容（序列化为 JSON string）
    importance: float = 0.5  # 初始重要性 [0.0, 1.0]
    entropy: float = 0.5  # 信息熵 [0.0, 1.0]
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    access_count: int = 0
    ttl: float = 3600.0
    sacred: bool = False
    tags: list[str] = field(default_factory=list)

    def calculate_weight(self, now: float, lambda_val: float = 0.0001) -> float:
        if self.sacred:
            return 1.0
        dt = now - self.last_accessed
        # V(node, t) = e^(-λ * Δt) * I(node) * (1 - H(node))
        r_t = math.exp(-lambda_val * dt)
        return r_t * self.importance * (1.0 - self.entropy)


class HoloMemory(BaseMembrane):
    """负责管理短时工作记忆 (WM) 与 长时固化记忆 (LTM) 的生命周期。"""

    MAX_WM_SIZE = 1000
    THETA_CONSOLIDATE = 0.4  # WM→LTM 固化的最低权值
    THETA_FORGET = 0.05  # LTM GC 遗忘阈值
    LAMBDA = 0.0001  # Ebbinghaus 遗忘速率（~3h 衰减至 0.7）
    CONSOLIDATE_BATCH_RATIO = 0.5  # 批量固化时保留的比例上限

    def __init__(self, db_path: str = None):
        # BaseMembrane 继承
        super().__init__(metadata_path="D-Memory/organs/holo_memory.py")
        self.db_path = db_path or os.environ.get(
            "BOS_MEMORY_DB", str(ProjectPaths.get_db_path("memory", "memory.db"))
        )
        # Working Memory (WM) 存储字典
        self.wm_store: dict[str, MNode] = {}
        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        """初始化 LTM 数据库。"""
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS ltm_nodes (
                key           TEXT    PRIMARY KEY,
                value         TEXT    NOT NULL,
                importance    REAL    NOT NULL DEFAULT 0.5,
                entropy       REAL    NOT NULL DEFAULT 0.5,
                created_at    REAL    NOT NULL,
                last_accessed REAL    NOT NULL,
                access_count  INTEGER NOT NULL DEFAULT 0,
                sacred        INTEGER NOT NULL DEFAULT 0,
                tags          TEXT    NOT NULL DEFAULT '[]'
            );"""
            )
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS ltm_tombstones (
                key        TEXT  NOT NULL,
                deleted_at REAL  NOT NULL DEFAULT (unixepoch('now', 'subsec')),
                reason     TEXT  NOT NULL
            );"""
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ltm_importance    ON ltm_nodes(importance);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ltm_last_accessed ON ltm_nodes(last_accessed);"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_ltm_sacred        ON ltm_nodes(sacred);")
            conn.commit()

    def _calculate_entropy(self, text: str) -> float:
        """归一化香农熵计算。N 取 max(total, 10) 防止短文本熵过高。"""
        if not text:
            return 1.0
        words = text.split()
        if not words:
            return 1.0
        counts = collections.Counter(words)
        total = len(words)
        entropy = 0.0
        for count in counts.values():
            p = count / total
            entropy -= p * math.log2(p)
        # 归一化: H / log2(N)。N 取 max(total, 10) 防止短文本熵过高。
        norm = math.log2(max(total, 10))
        return min(entropy / norm, 1.0)

    def write(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None:
        """写入 Working Memory。"""
        entropy = self._calculate_entropy(value)
        node = MNode(
            key=key,
            value=value,
            importance=importance,
            entropy=entropy,
            ttl=ttl,
            sacred=sacred,
            tags=tags or [],
        )
        self.wm_store[key] = node

        # 容量管理
        if len(self.wm_store) >= self.MAX_WM_SIZE:
            self._batch_consolidate()

    def _batch_consolidate(self) -> None:
        """WM 容量达上限时，按权值排序固化前 CONSOLIDATE_BATCH_RATIO 的节点。"""
        now = time.time()
        keys = list(self.wm_store.keys())
        keys.sort(key=lambda k: self.wm_store[k].calculate_weight(now, self.LAMBDA), reverse=True)
        cutoff = int(len(keys) * self.CONSOLIDATE_BATCH_RATIO)
        for k in keys[:cutoff]:
            self.consolidate(k)

    def read(self, key: str) -> str | None:
        """读取记忆（WM 优先，Miss 则查 LTM）。"""
        now = time.time()
        node = self.wm_store.get(key)
        if node:
            node.last_accessed = now
            node.access_count += 1
            return node.value

        # 查 LTM
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM ltm_nodes WHERE key = ?", (key,)).fetchone()
            if row:
                conn.execute(
                    "UPDATE ltm_nodes SET last_accessed = ?, access_count = access_count + 1 WHERE key = ?",
                    (now, key),
                )
                conn.commit()
                return row["value"]
        return None

    def consolidate(self, key: str) -> bool:
        """固化 WM 节点至 LTM。"""
        node = self.wm_store.pop(key, None)
        if not node:
            return False

        now = time.time()
        weight = node.calculate_weight(now, self.LAMBDA)
        # 权值低于阈值且非 sacred 则丢弃
        if weight < self.THETA_CONSOLIDATE and not node.sacred:
            self._add_tombstone(key, "ttl_expired_low_weight")
            return False

        with self._get_connection() as conn:
            conn.execute(
                """
            INSERT OR REPLACE INTO ltm_nodes (key, value, importance, entropy, created_at, last_accessed, access_count, sacred, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    node.key,
                    node.value,
                    node.importance,
                    node.entropy,
                    node.created_at,
                    node.last_accessed,
                    node.access_count,
                    1 if node.sacred else 0,
                    json.dumps(node.tags),
                ),
            )
            conn.commit()
        return True

    def _add_tombstone(self, key: str, reason: str) -> None:
        with self._get_connection() as conn:
            conn.execute("INSERT INTO ltm_tombstones (key, reason) VALUES (?, ?)", (key, reason))
            conn.commit()

    def forget(self, key: str) -> bool:
        """显式遗忘。"""
        found = False
        if self.wm_store.pop(key, None):
            found = True

        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM ltm_nodes WHERE key = ?", (key,))
            if cursor.rowcount > 0:
                found = True
            conn.commit()

        if found:
            self._add_tombstone(key, "explicit")
        return found

    def run_gc(self) -> dict[str, Any]:
        """垃圾回收。"""
        start_time = time.time()
        deleted_count = 0
        now = time.time()

        with self._get_connection() as conn:
            # Round 1: 权值失效清理
            rows = conn.execute(
                "SELECT key, importance, entropy, last_accessed, sacred FROM ltm_nodes"
            ).fetchall()
            for row in rows:
                if row["sacred"]:
                    continue
                dt = now - row["last_accessed"]
                v = math.exp(-self.LAMBDA * dt) * row["importance"] * (1.0 - row["entropy"])
                if v < self.THETA_FORGET:
                    conn.execute("DELETE FROM ltm_nodes WHERE key = ?", (row["key"],))
                    conn.execute(
                        "INSERT INTO ltm_tombstones (key, reason) VALUES (?, ?)",
                        (row["key"], "gc_round1"),
                    )
                    deleted_count += 1
            conn.commit()

            # Round 2: 容量强制清理
            count_row = conn.execute("SELECT COUNT(*) as cnt FROM ltm_nodes").fetchone()
            current_count = count_row["cnt"]
            if current_count > 900_000:
                to_delete_num = int(current_count * 0.1)
                conn.execute(
                    f"DELETE FROM ltm_nodes WHERE sacred = 0 ORDER BY last_accessed ASC LIMIT {to_delete_num}"
                )
                deleted_count += to_delete_num
                conn.commit()

            remaining = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()[0]

        return {
            "deleted": deleted_count,
            "remaining": remaining,
            "duration_ms": (time.time() - start_time) * 1000,
        }

    def get_stats(self) -> dict[str, Any]:
        with self._get_connection() as conn:
            ltm_count = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()[0]
        return {"wm_size": len(self.wm_store), "ltm_size": ltm_count, "max_wm": self.MAX_WM_SIZE}

    def validate_internal_state(self) -> bool:
        with self._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            return res == "ok"


if __name__ == "__main__":
    pass
