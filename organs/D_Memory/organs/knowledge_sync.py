from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'KnowledgeSynchronizer: Manages periodic and on-demand federated memory sync.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Knowledge Sync ≡ Module
# 内涵 ≝ {Knowledge, Sync}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeSync)}
# 功能 ⊢ {Knowledge_Sync, Init_Knowledge, Validate_Sync}
# =============================================================================



import asyncio
import logging

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.uri_router import Router
from organs.D_Memory.organs.storage_dal import SQLiteError

_log = logging.getLogger(__name__)


class KnowledgeSynchronizer(BaseMembrane):
    """
    [RFC-015] 知识同步器
    负责管理联邦记忆的周期性（Lazy）与按需（On-Demand）同步。
    """

    def __init__(self, sync_interval: int = 300) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/knowledge_sync.py")
        self.sync_interval = sync_interval
        self.is_running = False
        self._sync_task = None

    async def start(self) -> None:
        """启动后台同步循环。"""
        if self.is_running:
            return
        self.is_running = True
        self._sync_task = asyncio.create_task(self._sync_loop())
        _log.info(
            f"🚀 [KnowledgeSync] Background sync loop started (Interval: {self.sync_interval}s)"
        )

    async def stop(self) -> None:
        """停止后台同步循环。"""
        self.is_running = False
        if self._sync_task:
            self._sync_task.cancel()
            try:
                await self._sync_task
            except asyncio.CancelledError:
                pass
        _log.info("🛑 [KnowledgeSync] Background sync loop stopped.")

    async def _sync_loop(self) -> None:
        """周期性触发全网知识密度比对。"""
        while self.is_running:
            try:
                await self.perform_lazy_sync()
            except (
                ImportError,
                KeyError,
                OSError,
                RuntimeError,
                TypeError,
                ValueError,
                SQLiteError,
            ) as e:
                _log.error(f"[KnowledgeSync] Lazy sync failed: {e}")
            await asyncio.sleep(self.sync_interval)

    async def perform_lazy_sync(self) -> None:
        """
        [Lazy Sync] 周期性同步逻辑。
        1. 获取本地摘要 (Digest)。
        2. 寻找联邦邻居。
        3. 请求邻居的 Diff。
        """
        _log.info("🔍 [KnowledgeSync] Starting periodic lazy sync...")

        from .fact_graph import get_graph

        graph = get_graph()
        local_digest = graph.get_knowledge_digest()

        # 寻找邻居 (通过 Discovery)
        from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery

        # 寻找支持 memory/fact/diff 的节点
        neighbors = Discovery.lookup("bos://memory/fact/diff")

        if not neighbors:
            _log.debug("[KnowledgeSync] No neighbors found for sync.")
            return

        for node in neighbors:
            if node["node_id"] == local_digest["node_id"]:
                continue

            _log.info(f"📡 [KnowledgeSync] Pulling diff from node: {node['node_id']}")

            # 请求差异
            # 使用本地的最大 lamport 时钟作为起始点
            params = {
                "since_lamport": local_digest["stats"]["max_lamport"],
                "since_timestamp": local_digest["stats"]["last_updated"],
            }

            diff_res = await Router.call(
                "bos://gateway/federation/route_to_node",
                {
                    "node_id": node["node_id"],
                    "envelope": {
                        "uri": "bos://memory/fact/diff",
                        "params": params,
                    },
                },
            )

            if diff_res and isinstance(diff_res, dict) and diff_res.get("status") == "success":
                remote_facts = diff_res.get("facts", [])
                if remote_facts:
                    _log.info(
                        f"📥 [KnowledgeSync] Applying {len(remote_facts)} facts from {node['node_id']}"
                    )
                    graph.apply_sync({"facts": remote_facts})
                else:
                    _log.debug(f"[KnowledgeSync] Node {node['node_id']} has no new facts.")

    async def perform_on_demand_sync(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> None:
        """
        [On-Demand Sync] 按需同步逻辑。
        针对特定查询目标进行全网广播。
        """
        from .fact_graph import get_graph

        graph = get_graph()
        await graph.federated_query(
            {
                "sub": sub,
                "pred": pred,
                "obj": obj,
                "_local_only": False,  # 强制触发联邦搜索
            }
        )


# 单例
global_sync = KnowledgeSynchronizer()
