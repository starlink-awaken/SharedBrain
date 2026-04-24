"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'EmergencyAuditClient: Broadcasts failure details to swarm experts for RCA.'
---
"""

from __future__ import annotations

import asyncio
import logging
import time
import traceback
from typing import Any

from organs.D_Gateway.organs.reputation_ledger import ReputationLedger

_log = logging.getLogger(__name__)

class EmergencyAuditClient:
    """
    [TRK-042] 紧急审计客户端 (EmergencyAuditClient)
    当本地执行失败时，捕获上下文并广播给高声誉的 @Devil 节点进行分布式 RCA。
    """

    def __init__(self, ledger: ReputationLedger | None = None):
        self._ledger = ledger or ReputationLedger()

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

    async def _send_to_expert(self, node_id: str, payload: dict[str, Any]) -> bool:
        """
        通过传输层发送 EAR。
        """
        # Stub: real transport bridge deferred to Phase 2 Server integration
        _log.info("📤 [AuditClient] Sending EAR to expert %s", node_id)
        return True
