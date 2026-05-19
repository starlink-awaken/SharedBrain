from __future__ import annotations

import logging

_log = logging.getLogger(__name__)

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] ENERGY_CONSERVATION_AXIOM"
Summary: '能量分配器 (EnergyDistributor)：负责在意图粒子 DAG 中分配与重新平衡 EU 预算。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Energy Distributor ≡ Module
# 内涵 ≝ {Energy, Distributor}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, EnergyDistributor)}
# 功能 ⊢ {Energy_Distributor, Init_Energy, Validate_Distributor}
# =============================================================================


class EnergyDistributor(BaseMembrane):
    """能量分配引擎 - 系统的资源正义与代谢平衡中心"""

    def __init__(self, ledger: object | None = None) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/energy_distributor.py")
        self.ledger = ledger

        if self.ledger is None:
            try:
                from organs.D_Economy.organs.energy_ledger import EnergyLedger

                self.ledger = EnergyLedger()
            except ImportError:
                self.ledger = None

    def distribute(
        self,
        parent: object,
        children: list[object],
        strategy: str = "POOLING",
        explicit_shares: dict[str, float] | None = None,
    ) -> bool:
        """
        在子粒子间分配父粒子的预算。

        Args:
            parent: 父级 IntentParticle
            children: 子级 IntentParticle 列表
            strategy: 分配策略 (FIXED, BIDDING, POOLING)
            explicit_shares: 当 strategy=FIXED 时，显式指定每个 ID 的金额

        Returns:
            是否分配成功
        """
        if not children:
            return True

        total_budget = parent.estimated_eu
        _log.info(
            "🔋 [Economy] 正在执行能量分配 (%s): 总预算 %s EU -> %s 个子粒子",
            strategy,
            total_budget,
            len(children),
        )

        if strategy == "FIXED":
            if not explicit_shares:
                # 默认回退到平均分配
                share = total_budget / len(children)
                for child in children:
                    child.estimated_eu = share
            else:
                for child in children:
                    child.estimated_eu = explicit_shares.get(child.id, 0.0)

        elif strategy == "POOLING":
            share = total_budget / len(children)
            for child in children:
                child.estimated_eu = share
        elif strategy == "NONE":
            # 信任现有分配，不重新调整
            pass

        elif strategy == "BIDDING":
            # 1. 收集出价
            bids = []
            for child in children:
                bid = child.payload.get("bid_eu", 1.0)  # 默认出价 1.0
                bids.append(bid)

            total_bids = sum(bids)
            if total_bids == 0:
                # 均分
                share = total_budget / len(children)
                for child in children:
                    child.estimated_eu = share
            else:
                # 2. 按比例归一化分配
                for i, child in enumerate(children):
                    weight = bids[i] / total_bids
                    child.estimated_eu = total_budget * weight

        else:
            _log.warning("⚠️ [Economy] 未知分配策略: %s，采用均分", strategy)
            share = total_budget / len(children)
            for child in children:
                child.estimated_eu = share

        return True

    def validate_internal_state(self) -> bool:
        return True
