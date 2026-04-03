"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'TaskAuctioneer: Manages the distributed bidding process for visions.'
---
"""

from __future__ import annotations

import logging
import asyncio
from typing import Any, List, Dict, Optional
from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway

_log = logging.getLogger(__name__)

class TaskAuctioneer:
    """
    [TRK-038] 任务拍卖官 (TaskAuctioneer)
    负责广播任务请求 (RFP) 并收集、评估邻居节点的投标。
    """

    def __init__(self, auction_window: float = 2.0):
        self._auction_window = auction_window
        self._active_auctions: Dict[str, List[Dict[str, Any]]] = {}

    async def broadcast_rfp(self, rfp_data: Dict[str, Any]) -> bool:
        """
        向 Swarm 广播任务请求。
        """
        task_id = rfp_data.get("task_id")
        _log.info("📢 [Auctioneer] Broadcasting RFP for task: %s", task_id)
        
        # 使用 P2P 发现模块进行广播
        from organs.D_Gateway.organs.p2p_discovery import get_p2p
        response = await get_p2p().broadcast_rfp(rfp_data)
        
        if response.get("status") == "success":
            self._active_auctions[task_id] = []
            return True
        return False

    def submit_bid(self, task_id: str, bid_data: Dict[str, Any]) -> None:
        """
        接收来自邻居的投标。
        """
        if task_id in self._active_auctions:
            self._active_auctions[task_id].append(bid_data)
            _log.debug("📥 [Auctioneer] Received bid for %s from %s", 
                      task_id, bid_data.get("node_id"))

    def select_winner(self, bids: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        使用加权算法选择获胜投标。
        Score = (Reputation * 0.5) + (1 / BidPrice * 0.3) + (CapabilityMatch * 0.2)
        """
        if not bids:
            return None

        ranked_bids = []
        for bid in bids:
            reputation = bid.get("reputation", 0.0)
            price = max(bid.get("bid_price", 1.0), 0.1) # 避免除以零
            match = bid.get("capability_match", 0.0)
            
            score = (reputation * 0.5) + (1.0 / price * 0.3) + (match * 0.2)
            ranked_bids.append((score, bid))

        # 按分数降序排列
        ranked_bids.sort(key=lambda x: x[0], reverse=True)
        winner = ranked_bids[0][1]
        
        _log.info("🏆 [Auctioneer] Selected winner: %s (Score: %.2f)", 
                 winner.get("node_id"), ranked_bids[0][0])
        return winner

    async def run_auction(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        在拍卖窗口内收集并返回最佳投标。
        """
        await asyncio.sleep(self._auction_window)
        bids = self._active_auctions.pop(task_id, [])
        return self.select_winner(bids)
