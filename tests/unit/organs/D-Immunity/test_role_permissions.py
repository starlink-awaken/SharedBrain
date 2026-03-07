"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import shutil
import sys
import tempfile
import unittest

# Add paths
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../organs/D-Immunity/organs"))
)

from permission_checker import RolePermissionManager
from role_permissions import Action, Effect, RolePolicy


class TestRolePermissions(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.test_dir, "test_perms.db")
        self.manager = RolePermissionManager(self.db_path)

        # Setup basic policy
        self.role_id = "role-test-1"
        self.policy = RolePolicy(role_id=self.role_id)
        self.policy.add_permission(Action.READ.value, "memory:*")
        self.policy.add_permission(Action.WRITE.value, "memory:working")
        self.policy.add_permission(Action.WRITE.value, "memory:episodic", Effect.DENY)

        self.manager.save_policy(self.policy)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_basic_check(self):
        # Allowed explicitly
        self.assertTrue(
            self.manager.check_permission(self.role_id, Action.READ.value, "memory:working")
        )
        self.assertTrue(
            self.manager.check_permission(self.role_id, Action.READ.value, "memory:episodic")
        )

        # Denied explicitly
        self.assertFalse(
            self.manager.check_permission(self.role_id, Action.WRITE.value, "memory:episodic")
        )

        # Allowed explicitly specific
        self.assertTrue(
            self.manager.check_permission(self.role_id, Action.WRITE.value, "memory:working")
        )

        # Implicit deny (not in policy)
        self.assertFalse(
            self.manager.check_permission(self.role_id, Action.DELETE.value, "memory:working")
        )

    def test_inheritance(self):
        child_role = "role-child-1"
        child_policy = RolePolicy(role_id=child_role, parent_role_id=self.role_id)
        # Child adds specific permission
        child_policy.add_permission(Action.EXECUTE.value, "process:main")
        self.manager.save_policy(child_policy)

        # Check inherited allow
        self.assertTrue(
            self.manager.check_permission(child_role, Action.READ.value, "memory:working")
        )

        # Check inherited deny
        self.assertFalse(
            self.manager.check_permission(child_role, Action.WRITE.value, "memory:episodic")
        )

        # Check child specific
        self.assertTrue(
            self.manager.check_permission(child_role, Action.EXECUTE.value, "process:main")
        )

        # Check implicit deny propagated
        self.assertFalse(
            self.manager.check_permission(child_role, Action.DELETE.value, "memory:working")
        )


if __name__ == "__main__":
    unittest.main()
