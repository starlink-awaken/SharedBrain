"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'ReputationLedger: Tracks node reliability and manages swarm handshakes.'
---
"""

from __future__ import annotations

import logging
import sqlite3

_log = logging.getLogger(__name__)

class ReputationLedger:
    """
    [TRK-034] 声誉账本 (ReputationLedger)
    负责追踪 Swarm 节点的行为表现，管理 P2P 信任基础。
    """

    def __init__(self, db_path: str = None):
        if db_path is None:
            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
            self.db_path = str(PathResolver.resolve_db("gateway", "reputation.db"))
        else:
            self.db_path = db_path

        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """初始化声誉表。"""
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS node_reputation (
                    node_id TEXT PRIMARY KEY,
                    score REAL DEFAULT 0.0,
                    last_action TEXT,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def get_score(self, node_id: str) -> float:
        """获取节点的当前声誉分。"""
        try:
            with self._get_conn() as conn:
                row = conn.execute(
                    "SELECT score FROM node_reputation WHERE node_id = ?", (node_id,)
                ).fetchone()
                return row["score"] if row else 0.0
        except sqlite3.Error as e:
            _log.error("❌ [Reputation] Failed to get score: %s", e)
            return 0.0

    def update_score(self, node_id: str, delta: float, reason: str = "") -> bool:
        """更新节点声誉分。"""
        try:
            with self._get_conn() as conn:
                # 检查是否存在
                row = conn.execute("SELECT score FROM node_reputation WHERE node_id = ?", (node_id,)).fetchone()
                if not row:
                    conn.execute(
                        "INSERT INTO node_reputation (node_id, score, last_action) VALUES (?, ?, ?)",
                        (node_id, delta, reason)
                    )
                else:
                    new_score = row["score"] + delta
                    conn.execute(
                        "UPDATE node_reputation SET score = ?, last_action = ?, updated_at = CURRENT_TIMESTAMP WHERE node_id = ?",
                        (new_score, reason, node_id)
                    )
                conn.commit()
            _log.info("📊 [Reputation] Updated %s: %+.2f (%s)", node_id, delta, reason)
            return True
        except sqlite3.Error as e:
            _log.error("❌ [Reputation] Failed to update score: %s", e)
            return False

    def verify_handshake(self, node_id: str, challenge: str, signature: str) -> bool:
        """
        验证节点握手。
        Phase 3 简化版：目前仅验证签名格式并初始化声誉。
        """
        if not signature or signature == "":
            return False

        # 模拟验证逻辑
        is_valid = (signature == "valid-sig")

        if is_valid:
            # 初始化新节点
            if self.get_score(node_id) == 0.0:
                self.update_score(node_id, 0.0, "Initial handshake")
            _log.info("🤝 [Reputation] Handshake verified for node: %s", node_id)

        return is_valid

    def sync_with_peer(self, peer_id: str, peer_table: dict[str, float]) -> None:
        """
        与邻居同步声誉表，使用加权平均算法。
        NewScore = LocalScore * 0.6 + PeerScore * 0.4
        """
        _log.info("📡 [Reputation] Syncing reputation table with peer: %s", peer_id)
        
        for node_id, peer_score in peer_table.items():
            local_score = self.get_score(node_id)
            
            # 计算加权分
            # 这里的逻辑是：我们信任自己的观察 (60%)，但也参考邻居的意见 (40%)
            consensus_score = (local_score * 0.6) + (peer_score * 0.4)
            
            # 更新到数据库
            self._set_absolute_score(node_id, consensus_score, f"Sync from {peer_id}")

    def _set_absolute_score(self, node_id: str, score: float, reason: str) -> None:
        """内部方法：直接设置绝对分值。"""
        try:
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT INTO node_reputation (node_id, score, last_action) VALUES (?, ?, ?) "
                    "ON CONFLICT(node_id) DO UPDATE SET score = EXCLUDED.score, last_action = EXCLUDED.last_action, updated_at = CURRENT_TIMESTAMP",
                    (node_id, score, reason)
                )
                conn.commit()
        except sqlite3.Error as e:
            _log.error("❌ [Reputation] Failed to set absolute score: %s", e)
