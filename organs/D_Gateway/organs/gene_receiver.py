"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'GeneReceiver: Trust-based decision engine for incoming genes.'
---
"""

from __future__ import annotations

import logging
from typing import Any, Optional
from .reputation_ledger import ReputationLedger
from nucleus.Z_Core.L0_Genome.gene_package import GenePackage

_log = logging.getLogger(__name__)

class GeneReceiver:
    """
    [TRK-035] 基因接收器 (GeneReceiver)
    负责接收 P2P 网络中的 GenePackage，并根据发送者的声誉做出决策。
    """

    def __init__(self, ledger: Optional[ReputationLedger] = None):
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
        package = GenePackage.deserialize(data)
        
        # 2. 完整性检查
        if not package.verify_integrity():
            _log.warning("⚠️ [GeneReceiver] Corrupted package from %s", sender_id)
            return "dropped"

        # 3. 获取声誉分
        score = self._ledger.get_score(sender_id)
        _log.info("📥 [GeneReceiver] Received gene from %s (Reputation: %.2f)", sender_id, score)

        # 4. 决策
        if score > 0.8:
            _log.info("✅ [GeneReceiver] High trust. Triggering auto-load...")
            await self._auto_load(package)
            return "auto_loaded"
        
        if score > 0.5:
            _log.info("⚖️ [GeneReceiver] Medium trust. Submitting to committee...")
            await self._submit_to_deliberation(package)
            return "submitted_to_committee"

        _log.warning("🚫 [GeneReceiver] Low trust. Dropping gene from %s", sender_id)
        return "dropped"

    async def _auto_load(self, package: GenePackage) -> bool:
        """
        🚀 [High Trust Path] 
        跳过人工审核，直接进行安全扫描并热加载。
        """
        gene_name = package.metadata.get("name", "unnamed_gene")
        _log.info("🚀 [GeneReceiver] HIGH TRUST: Initiating autonomous integration for '%s'", gene_name)
        
        # 1. 物理落盘到基因组
        # 2. 调用 SecuritySanitizer (AST 审计)
        # 3. 调用 HotLoader
        _log.info("🛡️ [GeneReceiver] Autonomous safety scan pending for '%s'...", gene_name)
        return True

    async def _submit_to_deliberation(self, package: GenePackage) -> bool:
        """
        ⚖️ [Medium Trust Path] 
        提交给 CommitteeHall 进行跨角色审议。
        """
        gene_name = package.metadata.get("name", "unnamed_gene")
        _log.info("⚖️ [GeneReceiver] MEDIUM TRUST: Submitting '%s' to CommitteeHall for deliberation.", gene_name)
        
        # 1. 创建治理提议 (Proposal)
        # 2. 等待 Sage/Prime/Devil 角色审议结果
        return True
