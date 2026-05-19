from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import json
import logging
import os
import subprocess
import time

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] EU_USAGE_SYNC_ACTIVE"
---
"""
# 📉 能耗同步器 (Usage-to-EU Syncer)
# 职责: 将物理世界的 Token 消耗与 Quota 减少，映射为 B-OS 内部的 EU 代谢损耗。

_log = logging.getLogger(__name__)


class UsageToEUSyncer(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="D-Economy/organs/sync_usage_to_eu.py")
        self.cognitive_db = os.environ.get(
            "BOS_COGNITIVE_DB", str(ProjectPaths.get_core_db_path("cognitive.db"))
        )
        self.last_sync_data = {}  # 记录上次的 Used %

    def run_sync_cycle(self) -> None:
        """[核心] 执行一次物理能耗对账"""
        _log.info("📉 [Syncer] 正在执行全域能耗对账...")

        # 1. 从 codexbar 抓取最新数据
        raw_usage = self._fetch_physical_usage()

        # 2. 计算差值并划转 EU
        total_deduction = 0.0
        for provider, data in raw_usage.items():
            used_pct = data.get("usedPercent", 0.0)
            prev_used = self.last_sync_data.get(provider, used_pct)

            # 计算增量 (Used % 的变化)
            delta = max(0, used_pct - prev_used)
            if delta > 0:
                eu_tax = self._calculate_eu_tax(provider, delta)
                self._deduct_from_ledger(provider, eu_tax, delta)
                total_deduction += eu_tax

            self.last_sync_data[provider] = used_pct

        _log.info("✅ [Syncer] 对账完成。本次共代谢: %s EU", total_deduction)

    def _fetch_physical_usage(self) -> dict[str, dict[str, float]]:
        """调用 codexbar 获取真实数据"""
        usage_map = {}
        try:
            # 探测主流 Provider
            providers = ["claude", "gemini", "copilot", "kimi"]
            for p in providers:
                res = subprocess.run(
                    ["codexbar", "usage", "--provider", p, "--format", "json"],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if res.returncode == 0:
                    data = json.loads(res.stdout)
                    if data and len(data) > 0:
                        # 简化逻辑：取第一个账号的 Primary 额度
                        usage_map[p] = data[0]["usage"]["primary"]
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
            _log.error("⚠️ [Syncer] 物理探测失败: %s", e, exc_info=True)
        return usage_map

    def _calculate_eu_tax(self, provider: str, delta_pct: float) -> float:
        """汇率模型：1% 的额度消耗对应多少 EU"""
        rates = {
            "claude": 50.0,  # 付费版，税率高
            "gemini": 30.0,  # 消耗快，税率中
            "kimi": 10.0,  # 长文本，税率低
            "copilot": 5.0,  # 几乎免费
        }
        base_rate = rates.get(provider, 20.0)
        return delta_pct * base_rate

    def _deduct_from_ledger(self, provider: str, amount: float, delta: float) -> None:
        """在 EnergyLedger 中留下物理痕迹"""
        try:
            from organs.D_Economy.organs.energy_ledger import EnergyLedger

            ledger = EnergyLedger()
            ledger.deduct_eu(
                agent_id=f"provider-{provider}",
                operation="METABOLIC_SYNC",
                ref_id=f"delta_{delta:.2f}%",
            )
        except (ImportError, OSError, RuntimeError, AttributeError) as e:
            _log.debug("Failed to sync EU for provider %s: %s", provider, e, exc_info=True)

    def validate_internal_state(self) -> bool:
        return True


if __name__ == "__main__":
    syncer = UsageToEUSyncer()
    while True:
        syncer.run_sync_cycle()
        time.sleep(300)  # 每 5 分钟对账一次
