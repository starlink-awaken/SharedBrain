from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'TaskAuctioneer: Manages the distributed bidding process for visions.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Auctioneer ≡ Module
# 内涵 ≝ {Auctioneer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Auctioneer)}
# 功能 ⊢ {Init_Auctioneer, Execute_Auctioneer, Validate_Auctioneer}
# =============================================================================



import asyncio
import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)


def _get_p2p() -> object | None:
    try:
        discovery_module = importlib.import_module("organs.D_Gateway.organs.p2p_discovery")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("p2p_discovery unavailable") from exc
    get_p2p = getattr(discovery_module, "get_p2p", None)
    if not callable(get_p2p):
        raise AttributeError("p2p_discovery module missing get_p2p")
    return get_p2p()

class TaskAuctioneer:
    """
    [TRK-038] 任务拍卖官 (TaskAuctioneer)
    负责广播任务请求 (RFP) 并收集、评估邻居节点的投标。
    """

    def __init__(self, auction_window: float = 2.0, epsilon: float | None = None) -> None:
        from nucleus.Z_Microkernel.facades.market_config_facade import get_market_config

        self._config = get_market_config()

        self._auction_window = auction_window
        # 允许构造函数覆盖配置（主要用于测试）
        self._epsilon = epsilon if epsilon is not None else self._config.epsilon
        self._active_auctions: dict[str, list[dict[str, Any]]] = {}
        self._price_ceilings: dict[str, float] = {}

    async def broadcast_rfp(self, rfp_data: dict[str, Any]) -> bool:
        """
        向 Swarm 广播单个任务请求。
        """
        task_id = rfp_data.get("task_id")
        _log.info("📢 [Auctioneer] Broadcasting RFP for task: %s", task_id)

        # 使用 P2P 发现模块进行广播
        response = await _get_p2p().broadcast_rfp(rfp_data)

        if response.get("status") == "success":
            self._active_auctions[task_id] = []
            # [TRK-040] 存储价格天花板 (默认为预算)
            self._price_ceilings[task_id] = rfp_data.get("max_bid_price", rfp_data.get("eu_budget", 1000.0))
            return True
        return False

    async def broadcast_batch_rfp(self, batch_data: dict[str, Any]) -> bool:
        """
        [TRK-039] 向 Swarm 广播批量任务请求 (Batch RFP)。
        """
        vision_id = batch_data.get("vision_id", "unknown")
        tasks = batch_data.get("tasks", [])
        _log.info("📢 [Auctioneer] Broadcasting Batch RFP for vision: %s (%d tasks)",
                 vision_id, len(tasks))

        # 使用 P2P 发现模块进行广播
        response = await _get_p2p().broadcast_rfp(batch_data)

        if response.get("status") == "success":
            for task in tasks:
                t_id = task.get("id")
                if t_id:
                    self._active_auctions[t_id] = []
                    # [TRK-040] 存储批量任务中每个任务的价格天花板
                    self._price_ceilings[t_id] = task.get("max_bid_price", task.get("eu_budget", 1000.0))
            return True
        return False

    def submit_bid(self, task_id: str, bid_data: dict[str, Any]) -> None:
        """
        接收来自邻居的投标。
        """
        if task_id in self._active_auctions:
            # [TRK-040] 价格天花板检查
            price = bid_data.get("bid_price", 0.0)
            ceiling = self._price_ceilings.get(task_id, 1000.0)

            if price > ceiling:
                _log.warning("🚫 [Auctioneer] Rejected bid from %s: Price %.2f exceeds ceiling %.2f",
                            bid_data.get("node_id"), price, ceiling)
                return

            self._active_auctions[task_id].append(bid_data)
            _log.debug("📥 [Auctioneer] Received bid for %s from %s",
                      task_id, bid_data.get("node_id"))

    def select_winner(self, bids: list[dict[str, Any]]) -> dict[str, Any] | None:
        """
        使用加权算法选择获胜投标，并引入 Epsilon-Greedy 策略防止饥饿。

        策略：
        - 1-epsilon: 标准加权算法 (Reputation*W_Rep + 1/Price*W_Price + Match*W_Cap)
        - epsilon: 随机选择一个声誉 >= reputation_floor 的节点进行探索
        """
        if not bids:
            return None

        import random

        # [TRK-039] Epsilon-Greedy 探索路径
        if random.random() < self._epsilon:
            # 过滤掉声誉低于配置底线的节点，防止恶意注入
            eligible_for_exploration = [
                b for b in bids
                if b.get("reputation", 0.0) >= self._config.reputation_floor
            ]
            if eligible_for_exploration:
                winner = random.choice(eligible_for_exploration)
                _log.info("🎲 [Auctioneer] Exploration Path: Randomly selected %s (Rep: %.2f)",
                         winner.get("node_id"), winner.get("reputation"))
                return winner

        # 标准加权路径
        ranked_bids = []
        for bid in bids:
            reputation = bid.get("reputation", 0.0)
            price = max(bid.get("bid_price", 1.0), 0.1) # 避免除以零
            match = bid.get("capability_match", 0.0)

            # [TRK-040] 使用动态配置的权重
            score = (
                (reputation * self._config.weight_reputation) +
                (1.0 / price * self._config.weight_price) +
                (match * self._config.weight_capability)
            )
            ranked_bids.append((score, bid))

        # 按分数降序排列
        ranked_bids.sort(key=lambda x: x[0], reverse=True)
        winner = ranked_bids[0][1]

        _log.info("🏆 [Auctioneer] Standard Path: Selected winner %s (Score: %.2f)",
                 winner.get("node_id"), ranked_bids[0][0])
        return winner

    async def run_auction(self, task_id: str) -> dict[str, Any] | None:
        """
        在拍卖窗口内收集并返回最佳投标。
        """
        await asyncio.sleep(self._auction_window)
        bids = self._active_auctions.pop(task_id, [])
        winner = self.select_winner(bids)

        # [TRK-039] 广播拍卖结果，帮助其他节点调整定价
        if winner:
            await self.broadcast_market_result(task_id, winner)

        return winner

    async def broadcast_market_result(self, task_id: str, winner: dict[str, Any]) -> None:
        """
        [TRK-039] 广播拍卖结果。
        """
        result_data = {
            "type": "AUCTION_RESULT",
            "task_id": task_id,
            "winning_price": winner.get("bid_price"),
            "winning_reputation": winner.get("reputation")
        }
        _log.info("📊 [Auctioneer] Broadcasting result for %s: Price %.2f",
                 task_id, result_data["winning_price"])

        await _get_p2p().broadcast_rfp(result_data) # 复用广播接口
