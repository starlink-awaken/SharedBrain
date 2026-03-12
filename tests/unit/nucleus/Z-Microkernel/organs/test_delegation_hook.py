"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Delegation_Test ≡ Sovereign_Interface_Check
# 内涵 ≝ {Trigger, Intent_Escalation, Prime_Notification}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, DelegationHook)}
# 功能 ⊢ {ValidateEscalationParticle, ValidateNotificationFlow}
# =============================================================================
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from arbitrator import ConflictArbitrator

# Use the canonical full-path import to match the module identity used by
# arbitrator.py (which imports from organs.D_Execution.organs.intent_particle).
# Using the short-name import "from intent_particle import IntentParticle"
# produces a different sys.modules entry and breaks assertIsInstance checks.
from organs.D_Execution.organs.intent_particle import IntentParticle


class TestDelegationHook(unittest.TestCase):
    def setUp(self):
        self.mock_role_manager = MagicMock()
        self.arbitrator = ConflictArbitrator(role_manager=self.mock_role_manager)

    @patch("intent_digestor.Digestor.ingest")
    def test_trigger_arbitration_request(self, mock_ingest):
        """测试触发仲裁请求意图粒子"""
        # 强制触发委派 (通过 nucleus URI)
        uri = "bos://nucleus/DNA/axiom"
        winner, action = self.arbitrator.resolve(uri, ["agent-1"])

        self.assertEqual(action, "DELEGATE_TO_PRIME")

        # 模拟触发 Hook (此处逻辑需在 Arbitrator 中实现)
        request_particle = self.arbitrator.create_arbitration_request(
            uri, ["agent-1"], reason="Nucleus Protection"
        )

        self.assertIsInstance(request_particle, IntentParticle)
        self.assertIn("Arbitration Request", request_particle.intent)
        self.assertEqual(request_particle.priority, 10)  # 仲裁请求应为最高优先级
        self.assertEqual(request_particle.payload["target_uri"], uri)


if __name__ == "__main__":
    unittest.main()
