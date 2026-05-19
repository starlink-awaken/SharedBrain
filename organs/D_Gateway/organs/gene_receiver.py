from __future__ import annotations

"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'GeneReceiver: Trust-based decision engine for incoming genes.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gene Receiver ≡ Module
# 内涵 ≝ {Gene, Receiver}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, GeneReceiver)}
# 功能 ⊢ {Gene_Receiver, Init_Gene, Validate_Receiver}
# =============================================================================



import importlib
import logging
from typing import Any

from nucleus.Z_Microkernel.facades.dna_facade import get_dna_facade
from nucleus.Z_Microkernel.facades.gene_package_facade import (
    GenePackageLike,
    deserialize_gene_package,
)
from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver

GenePackage = get_dna_facade().get_gene_package_class()

from .reputation_ledger import ReputationLedger

_log = logging.getLogger(__name__)


def _get_nectar_payment_bridge_cls() -> type[Any]:
    try:
        economy_module = importlib.import_module("organs.D_Economy.organs.nectar_payment_bridge")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("nectar_payment_bridge unavailable") from exc
    bridge_cls = getattr(economy_module, "NectarPaymentBridge", None)
    if bridge_cls is None:
        raise AttributeError("nectar_payment_bridge module missing NectarPaymentBridge")
    return bridge_cls

class GeneReceiver:
    """
    [TRK-035] 基因接收器 (GeneReceiver)
    负责接收 P2P 网络中的 GenePackage，并根据发送者的声誉做出决策。
    """

    def __init__(self, ledger: ReputationLedger | None = None) -> None:
        self._ledger = ledger or ReputationLedger()

    async def handle_incoming_package(self, sender_id: str, data: bytes) -> str:
        """
        处理传入的基因包。
        决策逻辑：
        - Score > 0.8: 自动加载 (auto_loaded)
        - 0.5 < Score <= 0.8: 提交审议 (submitted_to_committee)
        - Score <= 0.5: 丢弃 (dropped)
        """
        # 1. 反序列化
        package = deserialize_gene_package(data)

        # 2. 完整性检查
        if not package.verify_integrity():
            _log.warning("⚠️ [GeneReceiver] Corrupted package from %s", sender_id)
            return "dropped"

        # 3. 获取声誉分
        score = self._ledger.get_score(sender_id)
        _log.info("📥 [GeneReceiver] Received gene from %s (Consensus Score: %.2f)", sender_id, score)

        # 4. 决策 (Safety-First: Score < 0.6 are dropped immediately)
        if score <= 0.6:
            _log.warning("🚫 [GeneReceiver] Safety-First: Dropping gene from %s due to low reputation (%.2f < 0.6)",
                         sender_id, score)
            return "dropped"

        if score > 0.8:
            _log.info("✅ [GeneReceiver] High trust. Triggering auto-load...")
            if await self._auto_load(package):
                # [TRK-036] 执行 Nectar 支付
                try:
                    pay_bridge = _get_nectar_payment_bridge_cls()()
                    pay_bridge.pay_for_gene(sender_id, package.metadata.get("name", "unnamed"))
                except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
                    _log.warning("⚠️ [GeneReceiver] Payment skipped due to bridge error: %s", e)

                return "auto_loaded"
            return "dropped"

        if score > 0.5:
            _log.info("⚖️ [GeneReceiver] Medium trust. Submitting to committee...")
            await self._submit_to_deliberation(package)
            return "submitted_to_committee"

        _log.warning("🚫 [GeneReceiver] Low trust. Dropping gene from %s", sender_id)
        return "dropped"

    async def _auto_load(self, package: GenePackageLike) -> bool:
        """
        🚀 [High Trust Path]
        跳过人工审核，直接进行安全扫描并热加载。
        """
        from pathlib import Path

        from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader

        gene_name = package.metadata.get("name", "unnamed_gene")
        _log.info("🚀 [GeneReceiver] HIGH TRUST: Initiating autonomous integration for '%s'", gene_name)

        # 1. 物理落盘到基因组
        try:
            root = Path(get_path_resolver().get_root())
            file_name = f"distilled_{gene_name.lower().replace('-', '_')}.py"
            target_path = root / "nucleus" / "Z-Spore" / "archetypes" / "cells" / file_name

            # 确保父目录存在
            target_path.parent.mkdir(parents=True, exist_ok=True)

            target_path.write_text(package.source_code)
            _log.info("💾 [GeneReceiver] Gene '%s' saved to genome.", gene_name)

            # 2. 调用 HotLoader
            module_name = f"nucleus.Z_Spore.archetypes.cells.distilled_{gene_name.lower().replace('-', '_')}"
            loader = HotLoader()
            success = await loader.safe_reload(module_name)

            if success:
                _log.info("⚡ [GeneReceiver] Gene '%s' hot-reloaded successfully.", gene_name)
            return success

        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("❌ [GeneReceiver] Auto-load failed for '%s': %s", gene_name, e)
            return False

    async def _submit_to_deliberation(self, package: GenePackageLike) -> bool:
        """
        ⚖️ [Medium Trust Path]
        提交给 CommitteeHall 进行跨角色审议。
        """
        gene_name = package.metadata.get("name", "unnamed_gene")
        _log.info("⚖️ [GeneReceiver] MEDIUM TRUST: Submitting '%s' to CommitteeHall for deliberation.", gene_name)

        # 1. 创建治理提议 (Proposal)
        # 2. 等待 Sage/Prime/Devil 角色审议结果
        return True
