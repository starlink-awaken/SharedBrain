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
# Arbitrator_Test ≡ System_Governance_Check
# 内涵 ≝ {Priority, Conflict_Resolution, Sovereign_Delegation}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, ConflictArbitrator)}
# 功能 ⊢ {ValidatePriorityResolution, ValidateDelegationTrigger}
# =============================================================================
import os
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Memory/organs"))

from arbitrator import ConflictArbitrator
from role_profile import Permissions, Personality, RoleProfile, RoleState, RoleType


class TestConflictArbitrator(unittest.TestCase):
    def setUp(self):
        self.mock_role_manager = MagicMock()
        self.arbitrator = ConflictArbitrator(role_manager=self.mock_role_manager)

        # 定义测试角色
        self.architect_role = RoleProfile(
            role_id="arch-1",
            name="Architect",
            type=RoleType.ARCHITECT,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality([], "", "", [], ""),
            permissions=Permissions(
                access_level=10, allowed_operations=[], resource_quota={}, domain_access=[]
            ),
            state=RoleState(None, None, datetime.now(), 0, "active"),
        )

        self.developer_role = RoleProfile(
            role_id="dev-1",
            name="Developer",
            type=RoleType.DEVELOPER,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality([], "", "", [], ""),
            permissions=Permissions(
                access_level=5, allowed_operations=[], resource_quota={}, domain_access=[]
            ),
            state=RoleState(None, None, datetime.now(), 0, "active"),
        )

    def test_resolve_by_priority(self):
        """测试基于优先级的冲突解决"""
        self.mock_role_manager.get_role.side_effect = lambda rid: {
            "arch-1": self.architect_role,
            "dev-1": self.developer_role,
        }.get(rid)

        # 建筑师 vs 开发者 -> 建筑师赢
        winner_id, action = self.arbitrator.resolve("bos://core/logic", ["arch-1", "dev-1"])
        self.assertEqual(winner_id, "arch-1")
        self.assertEqual(action, "GRANT")

    def test_resolve_equal_priority_delegation(self):
        """测试同优先级时的决策委派 (DELEGATE)"""
        # 创建另一个同级的开发者
        dev2 = RoleProfile(
            role_id="dev-2",
            name="Developer 2",
            type=RoleType.DEVELOPER,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality([], "", "", [], ""),
            permissions=Permissions(
                access_level=5, allowed_operations=[], resource_quota={}, domain_access=[]
            ),
            state=RoleState(None, None, datetime.now(), 0, "active"),
        )

        self.mock_role_manager.get_role.side_effect = lambda rid: {
            "dev-1": self.developer_role,
            "dev-2": dev2,
        }.get(rid)

        # 两个级别相同的开发者冲突 -> 委派给造物主
        winner_id, action = self.arbitrator.resolve("bos://core/logic", ["dev-1", "dev-2"])
        self.assertIsNone(winner_id)
        self.assertEqual(action, "DELEGATE_TO_PRIME")

    def test_nucleus_protection(self):
        """测试对核心代码 (nucleus/) 的强制委派"""
        self.mock_role_manager.get_role.return_value = self.architect_role

        # 即使是建筑师，修改 nucleus 核心也需要委派（系统级风险管控）
        winner_id, action = self.arbitrator.resolve("bos://nucleus/Z-Core/dna", ["arch-1"])
        self.assertIsNone(winner_id)
        self.assertEqual(action, "DELEGATE_TO_PRIME")

    def test_reject_all_if_no_competitors(self):
        """测试没有任何有效竞争者的情况"""
        self.mock_role_manager.get_role.return_value = None
        winner_id, action = self.arbitrator.resolve("bos://any", ["ghost-agent"])
        self.assertIsNone(winner_id)
        self.assertEqual(action, "REJECT_ALL")

    def test_delegate_if_no_role_manager(self):
        """测试没有 RoleManager 时的降级处理"""
        arb = ConflictArbitrator(role_manager=None)
        winner_id, action = arb.resolve("bos://any", ["agent-1"])
        self.assertIsNone(winner_id)
        self.assertEqual(action, "DELEGATE_TO_PRIME")

    def test_validate_internal_state(self):
        """测试自检逻辑"""
        self.assertTrue(self.arbitrator.validate_internal_state())


if __name__ == "__main__":
    unittest.main()
