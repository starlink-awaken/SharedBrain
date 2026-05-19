from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'TaskBidder: Evaluates RFPs and submits competitive bids for swarm tasks.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bidder ≡ Module
# 内涵 ≝ {Bidder}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Bidder)}
# 功能 ⊢ {Init_Bidder, Execute_Bidder, Validate_Bidder}
# =============================================================================



import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)


def _get_ledger() -> object | None:
    try:
        energy_module = importlib.import_module("organs.D_Economy.organs.energy_ledger")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        _log.info("⚠️ [Bidder] Energy ledger unavailable; using neutral balance. %s", exc)
        return None

    get_ledger = getattr(energy_module, "get_ledger", None)
    if not callable(get_ledger):
        _log.info("⚠️ [Bidder] Energy ledger module missing get_ledger(); using neutral balance.")
        return None
    return get_ledger()

class TaskBidder:
    """
    [TRK-038] 任务投标员 (TaskBidder)
    评估 RFP 并根据自身能力、EU 余额和系统负载提交 Nectar 投标。
    """

    def __init__(self, node_id: str) -> None:
        self.node_id = node_id
        self._capabilities: set[str] = set()
        self._consecutive_losses = 0
        self._price_multiplier = 1.0

    def add_capability(self, capability: str) -> None:
        """添加节点具备的能力。"""
        self._capabilities.add(capability)

    def evaluate_capability_match(self, rfp: dict[str, Any]) -> float:
        """
        评估能力匹配度 (0.0 - 1.0)。
        """
        required = set(rfp.get("capabilities", []))
        if not required:
            return 1.0

        matches = required.intersection(self._capabilities)
        return len(matches) / len(required)

    def calculate_bid_price(self, rfp: dict[str, Any], load: float = 0.5) -> float:
        """
        计算投标价格 (Nectar)。
        价格受以下因素影响：
        - RFP 预算
        - 本地 EU 余额 (余额越低，价格越高)
        - 系统负载 (负载越高，价格越高)
        - [TRK-039] 历史胜率 (连续失败会降低价格)
        """
        budget = rfp.get("eu_budget", 10.0)
        ledger = _get_ledger()
        balance = ledger.get_balance() if ledger is not None else 100.0

        # 基础价格为预算的 80%
        base_price = budget * 0.8

        # 根据负载调整 (+/- 20%)
        load_factor = (load - 0.5) * 0.4

        # 根据余额调整 (如果余额低于 100，每低 10 点加价 5%)
        scarcity_factor = 0.0
        if balance < 100.0:
            scarcity_factor = (100.0 - balance) / 100.0 * 0.5

        final_price = base_price * (1.0 + load_factor + scarcity_factor) * self._price_multiplier

        _log.debug("💰 [Bidder] Calculated bid: %.2f (Base: %.2f, Mult: %.2f)",
                  final_price, base_price, self._price_multiplier)
        return round(final_price, 2)

    def record_win(self) -> None:
        """[TRK-039] 记录获胜，重置价格折扣。"""
        self._consecutive_losses = 0
        self._price_multiplier = 1.0

    def record_loss(self) -> None:
        """[TRK-039] 记录失败，如果连续失败 3 次，价格降低 5%。"""
        self._consecutive_losses += 1
        if self._consecutive_losses >= 3:
            # 每次达到阈值降低 5%，最低降至 50%
            self._price_multiplier = max(0.5, self._price_multiplier * 0.95)
            _log.info("📉 [Bidder] Consecutive losses detected. Adjusted price multiplier: %.2f",
                     self._price_multiplier)

    def create_bid(self, rfp: dict[str, Any], load: float = 0.5) -> dict[str, Any]:
        """
        创建完整的投标 Payload。
        """
        task_id = rfp.get("task_id")
        match = self.evaluate_capability_match(rfp)

        if match < 0.1:
            return {} # 不符合基本要求

        price = self.calculate_bid_price(rfp, load)

        return {
            "node_id": self.node_id,
            "task_id": task_id,
            "bid_price": price,
            "capability_match": match,
            "reputation": 0.0, # 实际应从本地 ReputationLedger 获取
            "timestamp": 0.0 # 实际应为当前时间
        }

    def create_batch_bid(self, batch_rfp: dict[str, Any], load: float = 0.5) -> list[dict[str, Any]]:
        """
        [TRK-039] 针对批量 RFP 创建多个投标。
        """
        tasks = batch_rfp.get("tasks", [])
        bids = []
        for task in tasks:
            bid = self.create_bid(task, load)
            if bid:
                bids.append(bid)
        return bids
