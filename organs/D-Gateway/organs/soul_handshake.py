"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Soul handshake protocol for secure node identity verification in BOS federation.
Owner: bos-core
Version: 1.0.0
---
"""
import logging
import os
import time
from typing import Any

_log = logging.getLogger(__name__)

import httpx

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: '[!!] SOUL_HANDSHAKE'
Summary: 'Soul Handshake 协议实现 - 处理节点间认证与元数据交换'
---
"""
logger = logging.getLogger("bos.soul_handshake")

class SoulHandshake:
    """
    Soul Handshake 协议 (Phase 1 Task 2)
    负责分布式节点间的信任建立与状态对齐。
    """

    def __init__(self, node_id: str, cluster_key: str = None):
        self.node_id = node_id
        # 从环境变量或参数获取集群密钥
        self.cluster_key = cluster_key or os.environ.get("BOS_CLUSTER_KEY", "DEFAULT_SECRET_KEY")

    async def initiate_handshake(self, remote_ip: str, remote_port: int) -> dict[str, Any] | None:
        """
        向远程节点发起握手请求
        """
        url = f"http://{remote_ip}:{remote_port}/api/v1/handshake"
        logger.info(f"🤝 [SoulHandshake] Initiating handshake with {url}...")

        payload = {
            "node_id": self.node_id,
            "cluster_key": self.cluster_key,
            "timestamp": time.time(),
            "capabilities": self._get_local_capabilities()
        }

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(url, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        logger.info(f"✅ [SoulHandshake] Handshake successful with {data['data']['node_id']}")
                        return data["data"]
                    else:
                        logger.warning(f"❌ [SoulHandshake] Handshake rejected by {remote_ip}: {data.get('message')}")
                else:
                    logger.warning(f"⚠️ [SoulHandshake] Handshake failed with status {response.status_code}")
        except (httpx.HTTPError, OSError, ConnectionError) as e:
            logger.debug(f"Handshake initiation error: {e}")

        return None

    def verify_handshake(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        验证收到的握手请求
        """
        received_key = payload.get("cluster_key")
        remote_node_id = payload.get("node_id")

        if received_key != self.cluster_key:
            logger.warning(f"🛡️ [SoulHandshake] Unauthorized handshake attempt from {remote_node_id}")
            raise ValueError("Invalid cluster key")

        logger.info(f"🤝 [SoulHandshake] Verified handshake from {remote_node_id}")

        # 返回本节点信息供对方对齐
        return {
            "node_id": self.node_id,
            "status": "ALIVE",
            "capabilities": self._get_local_capabilities(),
            "timestamp": time.time()
        }

    def _get_local_capabilities(self) -> dict[str, Any]:
        """
        获取本地节点的能力快照
        """
        # 简化实现，实际应从 CapabilityRegistry 获取
        return {
            "execution": ["parallel_symphony", "git_worktree"],
            "memory": ["fact_graph", "vector_index"],
            "workers": ["cli_avatar", "internal_llm"]
        }
