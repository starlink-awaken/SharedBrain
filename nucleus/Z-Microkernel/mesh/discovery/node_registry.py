"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L1
Constraint: '[!!] NODE_REGISTRY'
Summary: '分布式节点注册表 - 跟踪集群内的活跃 B-OS 节点'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Node Registry ≡ Module
# 内涵 ≝ {Node, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, NodeRegistry)}
# 功能 ⊢ {Node_Registry, Init_Node, Validate_Registry}
# =============================================================================
import json
import logging
import os
import time
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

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
        self.db_path = db_path or os.path.join(
            root, str(ProjectPaths.get_core_db_path("discovery.db"))
        )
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
        from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import (
            SQLiteRelationalPlugin,
        )

        db = SQLiteRelationalPlugin(self.db_path)
        db.connect()
        db.execute(schema)
        db.disconnect()

    def register_node(
        self, node_id: str, ip: str, port: int, capabilities: dict[str, Any], verified: bool = False
    ):
        """
        注册或更新远程节点信息
        """
        logger.info(f"🌐 [NodeRegistry] Registering node: {node_id} @ {ip}:{port}")
        caps_str = json.dumps(capabilities)
        from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import (
            SQLiteRelationalPlugin,
        )

        db = SQLiteRelationalPlugin(self.db_path)
        db.connect()
        db.execute(
            """
            INSERT INTO cluster_nodes (node_id, ip, port, status, capabilities, last_seen, soul_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(node_id) DO UPDATE SET
                ip=excluded.ip, port=excluded.port, status='ALIVE',
                capabilities=excluded.capabilities, last_seen=excluded.last_seen,
                soul_verified=excluded.soul_verified
            """,
            (node_id, ip, port, "ALIVE", caps_str, time.time(), 1 if verified else 0),
        )
        db.disconnect()

    def unregister_node(self, node_id: str):
        """
        注销（标记为下线）节点
        """
        from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import (
            SQLiteRelationalPlugin,
        )

        db = SQLiteRelationalPlugin(self.db_path)
        db.connect()
        db.execute("UPDATE cluster_nodes SET status='OFFLINE' WHERE node_id=?", (node_id,))
        db.disconnect()

    def get_active_nodes(self) -> list[dict[str, Any]]:
        """
        获取所有活跃且通过验证的节点
        """
        threshold = time.time() - 60  # 1分钟超时
        from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import (
            SQLiteRelationalPlugin,
        )

        db = SQLiteRelationalPlugin(self.db_path)
        db.connect()
        try:
            return db.query(
                "SELECT * FROM cluster_nodes WHERE status='ALIVE' AND last_seen > ? AND soul_verified=1",
                (threshold,),
            )
        finally:
            db.disconnect()

    def validate_internal_state(self) -> bool:
        return os.path.exists(self.db_path)


# 全局单例 - 懒加载
_registry_instance: NodeRegistry | None = None


def get_node_registry() -> NodeRegistry:
    """获取全局 NodeRegistry 单例（懒加载）"""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = NodeRegistry()
    return _registry_instance


# 向后兼容 - 但不立即实例化
Registry = None  # 延迟到首次访问时初始化


def __getattr__(name):
    """模块级别的懒加载属性访问"""
    if name == "Registry":
        global Registry
        if Registry is None:
            Registry = get_node_registry()
        return Registry
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
