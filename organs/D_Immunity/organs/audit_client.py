from __future__ import annotations

"""
---
Type: Component
Status: ACTIVE
Version: 1.2.0
Owner: '@Prime'
Layer: L3
Summary: 'EmergencyAuditClient: Broadcasts failure details and applies Hive Fixes or Quarantines organs.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Audit Client ≡ Client
# 内涵 ≝ {Audit, Client}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AuditClient)}
# 功能 ⊢ {Audit_Client, Init_Audit, Validate_Client}
# =============================================================================



import asyncio
import importlib.util
import logging
import time
import traceback
from collections.abc import Mapping
from typing import Any, Protocol

from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader

from .organ_quarantine import OrganQuarantine

_log = logging.getLogger(__name__)


class ReputationLedgerLike(Protocol):
    def get_top_experts(self, skill: str, limit: int) -> list[Mapping[str, Any]]: ...


def _load_reputation_ledger() -> ReputationLedgerLike:
    module = __import__(
        "organs.D_Gateway.organs.reputation_ledger",
        fromlist=["ReputationLedger"],
    )
    return module.ReputationLedger()

class EmergencyAuditClient:
    """
    [TRK-042] 紧急审计客户端 (EmergencyAuditClient)
    当本地执行失败时，捕获上下文并广播给高声誉的 @Devil 节点进行分布式 RCA。
    同时支持将高置信度的 Hive Fix 通过 HotLoader 注入运行环境，或将不可靠器官隔离。
    """

    def __init__(self, ledger: ReputationLedgerLike | None = None) -> None:
        self._ledger = ledger or _load_reputation_ledger()
        self._hot_loader = HotLoader()
        self._quarantine = OrganQuarantine()

    def capture_failure(self, exception: Exception, code_snippet: str) -> dict[str, Any]:
        """
        捕获异常上下文。
        """
        _log.info("🚨 [AuditClient] Capturing failure for EAR...")
        return {
            "exception_type": type(exception).__name__,
            "traceback": traceback.format_exc(),
            "code_snippet": code_snippet,
            "timestamp": time.time()
        }

    async def broadcast_request(self, payload: dict[str, Any]) -> int:
        """
        寻找 @Devil 专家并广播审计请求。
        """
        experts = self._ledger.get_top_experts("SecurityAudit", 3)
        if not experts:
            _log.warning("⚠️ [AuditClient] No SecurityAudit experts found in swarm.")
            return 0

        targets = [e["node_id"] for e in experts]
        _log.info("📢 [AuditClient] Broadcasting EAR to %d experts: %s", len(targets), targets)

        results = await asyncio.gather(
            *[self._send_to_expert(node_id, payload) for node_id in targets],
            return_exceptions=True
        )

        success_count = sum(1 for r in results if r is True)
        return success_count

    async def remediate(self, fix_package: dict[str, Any]) -> bool:
        """
        [TRK-042] 自愈执行逻辑。
        高置信度 (>= 0.9) 执行 HotLoader 注入；低置信度执行隔离。
        """
        module_name = fix_package.get("module_name", "unknown")
        confidence = fix_package.get("confidence", 0.0)

        if confidence >= 0.9:
            return await self.apply_fix(fix_package)
        else:
            _log.warning("☣️ [AuditClient] Low confidence fix (%.2f). Moving to Quarantine.", confidence)
            return self._quarantine.quarantine(module_name, reason=f"Low confidence fix ({confidence:.2f})")

    async def apply_fix(self, fix_package: dict[str, Any]) -> bool:
        """
        [TRK-042] 桥接 HotLoader，自动应用来自 Swarm 的修复补丁。
        """
        module_name = fix_package.get("module_name")
        patch_code = fix_package.get("patch_code")

        if not module_name or not patch_code:
            _log.error("❌ [AuditClient] Invalid HiveFixPackage: missing module or code.")
            return False

        _log.info("🔥 [AuditClient] High-confidence fix received for %s. Applying via HotLoader...", module_name)

        # 1. 寻找物理路径
        spec = importlib.util.find_spec(module_name)
        if not spec or not spec.origin:
            _log.error("❌ [AuditClient] Cannot find module source for %s", module_name)
            return False

        # 2. 写入物理文件
        try:
            with open(spec.origin, "w", encoding="utf-8") as f:
                f.write(patch_code)
        except OSError as e:
            _log.error("❌ [AuditClient] Failed to write patch to disk: %s", e)
            return False

        # 3. 触发 HotLoader 原子重新加载
        reloaded = await self._hot_loader.safe_reload(module_name)
        return reloaded is not None

    async def _send_to_expert(self, node_id: str, payload: dict[str, Any]) -> bool:
        """
        通过传输层发送 EAR。
        """
        # Stub
        _log.info("📤 [AuditClient] Sending EAR to expert %s", node_id)
        return True
