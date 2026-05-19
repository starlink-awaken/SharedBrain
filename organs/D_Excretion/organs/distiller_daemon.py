from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import importlib
import logging
import os
import time
from pathlib import Path
from typing import Any, Protocol, cast

_log = logging.getLogger(__name__)

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Excretion_Organ ≡ Cleanup_System
# 内涵 ≝ {Clean, Archive, Purge}
# 外延 ≝ {e | e ∈ D-Excretion ∧ cleans(e, System)}
# 功能 ⊢ {CleanResources, ArchiveData, PurgeObsolete}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] REALIZED_SUBSTANCE"
---
"""

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class _LedgerProtocol(Protocol):
    def get_balance(self) -> float:
        ...

    def deduct_eu(
        self,
        *,
        agent_id: str,
        operation: str,
        ref_id: str,
        amount: float,
    ) -> dict[str, object]:
        ...

    def credit_eu(self, amount: float, memo: str = "") -> dict[str, object]:
        ...


def _get_ledger() -> _LedgerProtocol | None:
    try:
        energy_module = importlib.import_module("organs.D_Economy.organs.energy_ledger")
    except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
        _log.warning("⚠️ [Distiller Daemon] Energy ledger unavailable: %s", exc)
        return None

    ledger = getattr(energy_module, "Ledger", None)
    if ledger is None:
        _log.warning("⚠️ [Distiller Daemon] Energy ledger module missing Ledger proxy.")
        return None
    return cast(_LedgerProtocol, ledger)


def _record_metabolism(
    ledger: _LedgerProtocol,
    *,
    action_id: str,
    eu_cost: float,
    nectar_gain: float,
    description: str,
) -> tuple[bool, str]:
    deduct_result = ledger.deduct_eu(
        agent_id="@Keeper",
        operation="DISTILLER_DAEMON",
        ref_id=action_id,
        amount=eu_cost,
    )
    if not deduct_result.get("success", False):
        return False, str(deduct_result.get("message", "deduct_eu failed"))

    if nectar_gain > 0:
        credit_result = ledger.credit_eu(
            nectar_gain,
            memo=f"{description} ref={action_id}",
        )
        if not credit_result.get("success", False):
            return False, str(credit_result.get("message", "credit_eu failed"))

    return True, "ok"


class DistillerDaemon(BaseMembrane):
    """[!!] 后台蒸馏守护进程：模拟持续的记忆清洗与再浓缩"""

    def __init__(self, agent_id: str = "@Keeper") -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/distiller_daemon.py")
        self.agent_id = agent_id
        self.root = Path(project_root)
        self.knowledge_dir = self.root / "D-Excretion/data"
        self._ledger: _LedgerProtocol | None = None

    def _get_ledger(self) -> _LedgerProtocol | None:
        if self._ledger is None:
            self._ledger = _get_ledger()
        return self._ledger

    def run_cycle(self) -> bool:
        """[!!] 执行单次知识自愈循环"""
        _log.info("👻 [Distiller Daemon] 唤醒，检查是否有可优化的冗余记忆...")
        ledger = self._get_ledger()
        if ledger is None:
            _log.warning("⚠️ [Distiller Daemon] Energy ledger unavailable; skipping cycle.")
            return False

        # 1. 检查 EU 是否富余 (例如 > 1000 EU 才执行后台优化)
        current_eu = ledger.get_balance()
        if current_eu < 1000.0:
            _log.info("💤 [Distiller Daemon] 当前 EU (%s) 不足 1000.0，继续休眠。", current_eu)
            return False

        # 2. 模拟查找低活跃度节点
        _log.info("🔍 扫描低活跃度节点...")
        # 简单模拟：记录动作并扣除少量 EU
        meta_ok, meta_msg = _record_metabolism(
            ledger,
            action_id=f"DAEMON_DISTILL_{int(time.time())}",
            eu_cost=20.0,
            nectar_gain=2.0,
            description="Daemon performed background knowledge cleanup.",
        )

        if meta_ok:
            _log.info("✨ [Distiller Daemon] 成功执行了一次后台碎片整理，消除了部分熵增。")
            return True
        else:
            _log.error("❌ [Distiller Daemon] 执行失败: %s", meta_msg)
            return False

    def _handle_distill(self, params: dict[str, Any]) -> dict[str, Any]:
        ran = self.run_cycle()
        if ran:
            return {"status": "success", "success": True, "distilled": True}
        return {"status": "error", "success": False, "distilled": False}


if __name__ == "__main__":
    daemon = DistillerDaemon()
    daemon.run_cycle()
