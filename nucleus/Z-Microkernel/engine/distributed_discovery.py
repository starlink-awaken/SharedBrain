# distributed_discovery.py
import os
import sqlite3
import time
import socket
from typing import Optional, List
from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider

class DistributedDiscovery:
    """
    全域寻址原型 (Holographic Routing Prototype)。
    模拟分布式节点下的服务发现与路由同步。
    """

    REGISTRY_DB = "nucleus/Z-Microkernel/data/discovery.db"

    def __init__(self, node_id: Optional[str] = None):
        self.node_id = node_id or socket.gethostname()
        self.db_path = os.path.abspath(os.path.join(os.environ.get("BOS_ROOT", "."), self.REGISTRY_DB))
        self._init_db()

    def _init_db(self):
        schema = """
        CREATE TABLE IF NOT EXISTS service_nodes (
            uri TEXT,
            node_id TEXT,
            endpoint TEXT,
            last_seen REAL,
            status TEXT,
            PRIMARY KEY (uri, node_id)
        );
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def register(self, uri: str, endpoint: str):
        """将本地器官注册到分布式总线"""
        conn = PersistenceProvider.get_connection(self.db_path)
        try:
            with conn:
                conn.execute(
                    "INSERT INTO service_nodes (uri, node_id, endpoint, last_seen, status) VALUES (?, ?, ?, ?, ?) "
                    "ON CONFLICT(uri, node_id) DO UPDATE SET endpoint=excluded.endpoint, last_seen=excluded.last_seen, status='ALIVE'",
                    (uri, self.node_id, endpoint, time.time(), "ALIVE")
                )
            print(f"📡 [Discovery] Registered {uri} on node {self.node_id}")
        finally:
            conn.close()

    def lookup(self, uri: str) -> List[dict]:
        """寻找提供该 URI 服务的所有活跃节点"""
        conn = PersistenceProvider.get_connection(self.db_path)
        # 认为 30秒内有心跳的节点为活跃
        threshold = time.time() - 30
        rows = conn.execute(
            "SELECT node_id, endpoint FROM service_nodes WHERE uri = ? AND last_seen > ? AND status = 'ALIVE'",
            (uri, threshold)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

# 全局单例
Discovery = DistributedDiscovery()
