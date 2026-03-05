"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L1
Constraint: '[!!] NODE_REGISTRY'
Summary: '分布式节点注册表 - 跟踪集群内的活跃 B-OS 节点'
---
"""
import json
import logging
import os
import sqlite3
import time
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


logger = logging.getLogger("bos.node_registry")

class NodeRegistry(BaseMembrane):
    """
    分布式节点表 (Phase 1 Task 3)
    管理集群内所有已知 B-OS 节点的生命周期。
    """

    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/node_registry.py")
        root = os.environ.get("BOS_ROOT", os.getcwd())
        self.db_path = db_path or os.path.join(root, "nucleus/Z-Microkernel/data/discovery.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        schema = """
        CREATE TABLE IF NOT EXISTS cluster_nodes (
            node_id TEXT PRIMARY KEY,
            ip TEXT,
            port INTEGER,
            status TEXT,
            capabilities TEXT,
            last_seen REAL,
            soul_verified INTEGER DEFAULT 0
        );
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(schema)
            conn.commit()

    def register_node(self, node_id: str, ip: str, port: int, capabilities: dict[str, Any], verified: bool = False):
        """
        注册或更新远程节点信息
        """
        logger.info(f"🌐 [NodeRegistry] Registering node: {node_id} @ {ip}:{port}")
        caps_str = json.dumps(capabilities)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO cluster_nodes (node_id, ip, port, status, capabilities, last_seen, soul_verified)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(node_id) DO UPDATE SET
                    ip=excluded.ip, port=excluded.port, status='ALIVE',
                    capabilities=excluded.capabilities, last_seen=excluded.last_seen,
                    soul_verified=excluded.soul_verified
                """,
                (node_id, ip, port, "ALIVE", caps_str, time.time(), 1 if verified else 0)
            )
            conn.commit()

    def unregister_node(self, node_id: str):
        """
        注销（标记为下线）节点
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE cluster_nodes SET status='OFFLINE' WHERE node_id=?", (node_id,))
            conn.commit()

    def get_active_nodes(self) -> list[dict[str, Any]]:
        """
        获取所有活跃且通过验证的节点
        """
        threshold = time.time() - 60 # 1分钟超时
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM cluster_nodes WHERE status='ALIVE' AND last_seen > ? AND soul_verified=1",
                (threshold,)
            ).fetchall()
            return [dict(r) for r in rows]

    def validate_internal_state(self) -> bool:
        return os.path.exists(self.db_path)

# 全局单例
Registry = NodeRegistry()
