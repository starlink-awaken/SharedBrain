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
# Test Role State Persistence ≡ Test
# 内涵 ≝ {Test, Role, State, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleStatePersistence)}
# 功能 ⊢ {Test_Role, Role_State, State_Init}
# =============================================================================
# test_role_state_persistence.py
import os
import unittest
from datetime import UTC, datetime

from organs.D_Memory.organs.role_runtime_state import (
    RoleRuntimeState,
    SQLiteRoleRuntimeStateStorage,
)


class TestRoleStatePersistence(unittest.TestCase):
    """测试角色状态持久化与崩溃恢复"""

    DB_PATH = "organs/D-Memory/data/persistence_test.db"

    def setUp(self):
        root = os.environ.get("BOS_ROOT", ".")
        self.full_db_path = os.path.join(root, self.DB_PATH)
        
        # Ensure parent directory exists
        os.makedirs(os.path.dirname(self.full_db_path), exist_ok=True)
        
        if os.path.exists(self.full_db_path):
            os.remove(self.full_db_path)

        self.storage = SQLiteRoleRuntimeStateStorage(db_path=self.DB_PATH)

    def test_save_and_recover(self):
        """测试保存状态并模拟重启后恢复"""
        role_id = "test-architect"
        state = RoleRuntimeState(
            role_id=role_id,
            current_worker="gemini-cli",
            current_task_id="task-101",
            session_id="session-xyz",
            last_active=datetime.now(UTC),
            version=5,
        )

        # 1. 保存状态
        self.storage.save(state)

        # 2. 模拟“重启”：创建一个新的存储实例，指向同一个 DB
        new_storage = SQLiteRoleRuntimeStateStorage(db_path=self.DB_PATH)
        recovered = new_storage.get(role_id)

        # 3. 验证数据一致性
        self.assertIsNotNone(recovered)
        self.assertEqual(recovered.current_worker, "gemini-cli")
        self.assertEqual(recovered.current_task_id, "task-101")
        self.assertEqual(recovered.version, 5)
        print(f"✅ 状态恢复成功: Role={role_id}, Task={recovered.current_task_id}")

    def test_update_upsert(self):
        """测试更新状态（Upsert）"""
        role_id = "test-executor"
        state1 = RoleRuntimeState(role_id=role_id, current_task_id="T1")
        self.storage.save(state1)

        state2 = RoleRuntimeState(role_id=role_id, current_task_id="T2", version=2)
        self.storage.save(state2)

        updated = self.storage.get(role_id)
        self.assertEqual(updated.current_task_id, "T2")
        self.assertEqual(updated.version, 2)
        print("✅ 状态更新 (Upsert) 成功")


if __name__ == "__main__":
    unittest.main()
