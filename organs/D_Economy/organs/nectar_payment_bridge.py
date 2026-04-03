"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'NectarPaymentBridge: Handles metabolic costs for swarm gene exchange.'
---
"""

from __future__ import annotations

import logging
from typing import Any, Optional
from .energy_ledger import EnergyLedger, get_ledger

_log = logging.getLogger(__name__)

class NectarPaymentBridge:
    """
    [TRK-036] Nectar 支付桥接器 (NectarPaymentBridge)
    负责在基因共享过程中执行经济结算。
    """

    def __init__(self, ledger: Optional[EnergyLedger] = None):
        self._ledger = ledger or get_ledger()

    def pay_for_gene(self, sender_id: str, gene_name: str, amount: float = 10.0) -> bool:
        """
        为接收到的基因支付 Nectar。
        """
        try:
            # 1. 扣除本地 EU
            local_res = self._ledger.deduct_eu(
                agent_id="@System",
                operation="GENE_PURCHASE",
                amount=amount,
                ref_id=f"gene:{gene_name}"
            )
            
            if local_res.get("status") != "success":
                _log.warning("⚠️ [Economy] Payment failed: Insufficient EU for gene '%s'", gene_name)
                return False

            # 2. 奖励发送者
            # 获取当前最新的全局余额
            current_global_balance = self._ledger.get_balance()
            new_global_balance = current_global_balance + amount

            # 直接注入一条正向流水给发送者，同时增加全局余额
            self._ledger._handle_consume({
                "agent_id": sender_id,
                "amount": -amount, # 这里给 handle_consume 传负数 amount 实际上会变成正向流入 (见 ledger 实现)
                "operation": "GENE_SALE",
                "reason": f"Sold gene {gene_name} to @System",
                "ref_id": f"gene:{gene_name}"
            })

            _log.info("💰 [Economy] Transferred %.2f Nectar to %s for gene '%s'", 
                     amount, sender_id, gene_name)
            return True

        except Exception as e:
            _log.error("❌ [Economy] Payment bridge error: %s", e)
            return False
