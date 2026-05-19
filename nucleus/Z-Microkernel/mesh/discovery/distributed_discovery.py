from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for distributed_discovery.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Distributed Discovery ≡ Module
# 内涵 ≝ {Distributed, Discovery}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DistributedDiscovery)}
# 功能 ⊢ {Distributed_Discovery, Init_Distributed, Validate_Discovery}
# =============================================================================
# distributed_discovery.py
import logging
import socket
import time

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)


class DistributedDiscovery:
    """
    全域寻址原型 (Holographic Routing Prototype)。
    模拟分布式节点下的服务发现与路由同步。
    """

    REGISTRY_DB = str(ProjectPaths.get_core_db_path("discovery.db"))

    def __init__(self, node_id: str | None = None):
        self.node_id = node_id or socket.gethostname()
        self.db_path = str(ProjectPaths.get_core_db_path("discovery.db"))
        self._init_db()

    def _init_db(self):
        schema = """
        CREATE TABLE IF NOT EXISTS service_nodes (
            uri TEXT,
            node_id TEXT,
            endpoint TEXT,
            last_seen REAL,
            status TEXT,
            capabilities TEXT DEFAULT '{}',
            load_score REAL DEFAULT 0.0,
            PRIMARY KEY (uri, node_id)
        );
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def register(self, uri: str, endpoint: str, capabilities: dict = None, load_score: float = 0.0):
        """将本地器官注册到分布式总线"""
        import json

        conn = PersistenceProvider.get_connection(self.db_path)
        caps_str = json.dumps(capabilities) if capabilities else "{}"
        try:
            with conn:
                conn.execute(
                    "INSERT INTO service_nodes (uri, node_id, endpoint, last_seen, status, capabilities, load_score) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?) "
                    "ON CONFLICT(uri, node_id) DO UPDATE SET "
                    "endpoint=excluded.endpoint, last_seen=excluded.last_seen, status='ALIVE', "
                    "capabilities=excluded.capabilities, load_score=excluded.load_score",
                    (uri, self.node_id, endpoint, time.time(), "ALIVE", caps_str, load_score),
                )
            _log.info(
                f"📡 [Discovery] Registered {uri} on node {self.node_id} (Load: {load_score:.2f})"
            )
        finally:
            conn.close()

    def lookup(self, uri: str) -> list[dict]:
        """寻找提供该 URI 服务的所有活跃节点，按负载分排序"""
        self._init_db()  # 确保表存在
        conn = PersistenceProvider.get_connection(self.db_path)
        # 认为 30秒内有心跳的节点为活跃
        threshold = time.time() - 30
        rows = conn.execute(
            "SELECT node_id, endpoint, capabilities, load_score FROM service_nodes "
            "WHERE uri = ? AND last_seen > ? AND status = 'ALIVE' "
            "ORDER BY load_score ASC",
            (uri, threshold),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]


# 全局单例
Discovery = DistributedDiscovery()
