"""
---
Type: Organ
Status: Active
Layer: L3
Summary: Cross-node router for distributing messages across registered BOS nodes.
Owner: bos-core
Version: 1.0.0
---
"""
import json
import logging
import os
from typing import Any

import httpx

_log = logging.getLogger(__name__)


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: '[!!] CROSS_NODE_ROUTING'
Summary: '跨节点任务路由 - 基于 CapabilityRegistry 进行远端派发'
---
"""
logger = logging.getLogger("bos.cross_node_router")

class CrossNodeRouter:
    """
    负责将本地无法处理的 IntentParticle 通过 D-Gateway 派发到远程节点
    (Phase 2)
    """

    def __init__(self, node_registry=None):
        self.registry = node_registry
        if not self.registry:
            # 动态加载 Z-Microkernel 的 NodeRegistry
            try:
                import sys
                root = os.environ.get("BOS_ROOT", os.getcwd())
                kernel_path = os.path.join(root, "nucleus/Z-Microkernel/organs")
                if kernel_path not in sys.path:
                    sys.path.insert(0, kernel_path)
                from node_registry import Registry
                self.registry = Registry
            except ImportError as e:
                logger.error(f"Failed to load NodeRegistry: {e}")

    async def dispatch_to_remote(self, task_payload: dict[str, Any], required_capability: str) -> dict[str, Any] | None:
        """
        寻找具备 required_capability 的活跃远程节点并派发任务
        """
        if not self.registry:
            return None

        nodes = self.registry.get_active_nodes()
        target_node = None

        for node in nodes:
            try:
                caps = json.loads(node["capabilities"])
                # 简化检查：如果在 capabilities 的 values 列表里
                all_caps = []
                for v in caps.values():
                    if isinstance(v, list):
                        all_caps.extend(v)
                if required_capability in all_caps:
                    target_node = node
                    break
            except (json.JSONDecodeError, TypeError, KeyError):
                continue

        if not target_node:
            logger.warning(f"No active node found with capability: {required_capability}")
            return None

        ip = target_node["ip"]
        port = target_node["port"]
        url = f"http://{ip}:{port}/api/v1/tasks/dispatch"

        logger.info(f"🚀 [CrossNodeRouter] Dispatching task to remote node {target_node['node_id']} via {url}")

        # 封装请求并带上本节点的 auth token (这里简化，直接使用 cluster key)
        headers = {
            "Authorization": f"Bearer {os.environ.get('BOS_CLUSTER_KEY', 'DEFAULT_SECRET_KEY')}"
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=task_payload, headers=headers)
                if response.status_code == 200:
                    return response.json().get("data")
                else:
                    logger.error(f"Remote dispatch failed with {response.status_code}: {response.text}")
        except (httpx.HTTPError, OSError, ConnectionError) as e:
            logger.error(f"Error communicating with remote node: {e}")

        return None

