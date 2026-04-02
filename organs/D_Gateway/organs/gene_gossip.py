"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'GeneGossipTransmitter: Trust-aware P2P broadcasting of evolved logic.'
---
"""

from __future__ import annotations

import logging
import asyncio
from typing import Any, List, Optional
from .reputation_ledger import ReputationLedger
from nucleus.Z_Core.L0_Genome.gene_package import GenePackage

_log = logging.getLogger(__name__)

class GeneGossipTransmitter:
    """
    [TRK-035] 基因 Gossip 发送器 (GeneGossipTransmitter)
    负责将本地提炼的 Archetypes (GenePackage) 广播给高声誉的邻居节点。
    """

    def __init__(
        self, 
        ledger: Optional[ReputationLedger] = None, 
        dht: Any = None,
        min_reputation: float = 0.7
    ):
        self._ledger = ledger or ReputationLedger()
        self._dht = dht
        self._min_reputation = min_reputation

    async def broadcast_gene(self, package: GenePackage) -> int:
        """
        寻找高声誉邻居并广播基因。
        Returns: 成功发送的节点数量。
        """
        if not self._dht:
            _log.warning("⚠️ [Gossip] DHT not available, cannot broadcast.")
            return 0

        neighbors = await self._dht.get_neighbors()
        targets = []
        
        for node_id in neighbors:
            score = self._ledger.get_score(node_id)
            if score >= self._min_reputation:
                targets.append(node_id)
            else:
                _log.debug("⏩ [Gossip] Skipping node %s (Reputation: %.2f)", node_id, score)

        if not targets:
            _log.info("ℹ️ [Gossip] No high-reputation neighbors found for broadcast.")
            return 0

        _log.info("🧬 [Gossip] Broadcasting gene to %d targets...", len(targets))
        
        results = await asyncio.gather(
            *[self._send_to_peer(node_id, package) for node_id in targets],
            return_exceptions=True
        )
        
        success_count = sum(1 for r in results if r is True)
        return success_count

    async def _send_to_peer(self, node_id: str, package: GenePackage) -> bool:
        """
        通过 P2P 传输层发送基因包。
        (实际实现将调用 D_Gateway 的 transport 接口)
        """
        try:
            # TODO: 实现真正的 P2P 发送逻辑
            # 目前在测试中会被 mock 覆盖
            _log.info("📤 [Gossip] Sending package to %s", node_id)
            return True
        except Exception as e:
            _log.error("❌ [Gossip] Failed to send to %s: %s", node_id, e)
            return False
