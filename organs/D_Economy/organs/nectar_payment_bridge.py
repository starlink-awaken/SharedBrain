from __future__ import annotations

"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'NectarPaymentBridge: Handles metabolic costs for swarm gene exchange.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Nectar Payment Bridge ≡ Module
# 内涵 ≝ {Nectar, Payment, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, NectarPaymentBridge)}
# 功能 ⊢ {Nectar_Payment, Payment_Bridge, Bridge_Init}
# =============================================================================



import importlib
import logging
from typing import Any

from .energy_ledger import EnergyLedger, get_ledger

_log = logging.getLogger(__name__)


def _get_state_lock_cls() -> type[Any]:
    gateway_module = importlib.import_module("organs.D_Gateway.organs.state_lock")
    lock_cls = getattr(gateway_module, "DHTStateLock", None)
    if lock_cls is None:
        raise AttributeError("state_lock module missing DHTStateLock")
    return lock_cls

class NectarPaymentBridge:
    """
    [TRK-036] Nectar 支付桥接器 (NectarPaymentBridge)
    负责在基因共享过程中执行经济结算。
    """

    def __init__(self, ledger: EnergyLedger | None = None) -> None:
        self._ledger = ledger or get_ledger()

    async def pay_for_gene_async(self, sender_id: str, gene_name: str, amount: float = 10.0) -> bool:
        """
        [TRK-038] 异步支付接口，包含分布式锁以确保交易安全。
        """
        lock = _get_state_lock_cls()()

        lock_id = f"payment:{sender_id}:{gene_name}"

        # 1. 获取分布式锁
        if not await lock.acquire(lock_id, owner="@System", ttl=5.0):
            _log.warning("🔒 [Economy] Transaction lock busy for: %s", lock_id)
            return False

        try:
            # 2. 执行支付逻辑 (复用同步逻辑但通过异步接口调用)
            return self.pay_for_gene(sender_id, gene_name, amount)
        finally:
            # 3. 释放锁
            await lock.release(lock_id, owner="@System")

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

        except (OSError, ValueError, RuntimeError) as e:
            _log.error("❌ [Economy] Payment bridge error: %s", e)
            return False
