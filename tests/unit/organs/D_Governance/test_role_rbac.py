from __future__ import annotations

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
# Test Role Rbac ≡ Test
# 内涵 ≝ {Test, Role, Rbac}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleRbac)}
# 功能 ⊢ {Test_Role, Role_Rbac, Rbac_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import tempfile
import unittest
from pathlib import Path

from organs.D_Governance.organs.role_rbac import (
    Permission,
    RolePermissionSet,
    RoleRBAC,
)


class TestRoleRBACInit(unittest.TestCase):
    """Initialization."""

    def test_init_memory(self):
        rbac = RoleRBAC()
        self.assertEqual(rbac.list_roles(), [])
        rbac.close()

    def test_init_file_db(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "rbac.db"
            rbac = RoleRBAC(db_path=db)
            self.assertTrue(db.exists())
            rbac.close()


class TestPermissionManagement(unittest.TestCase):
    """Define / get / remove / list permissions."""

    def setUp(self):
        self.rbac = RoleRBAC()

    def tearDown(self):
        self.rbac.close()

    def test_define_and_get(self):
        perms = [Permission("bos://exec/*", ["read", "execute"])]
        pset = self.rbac.define_permissions("admin", perms, max_eu=200.0)
        self.assertIsInstance(pset, RolePermissionSet)
        self.assertEqual(pset.role_id, "admin")
        self.assertEqual(pset.max_eu_budget, 200.0)
        got = self.rbac.get_permissions("admin")
        self.assertIsNotNone(got)
        self.assertEqual(got.role_id, "admin")

    def test_get_nonexistent(self):
        self.assertIsNone(self.rbac.get_permissions("nope"))

    def test_remove_permissions(self):
        self.rbac.define_permissions("r1", [Permission("bos://*", ["read"])])
        self.assertTrue(self.rbac.remove_permissions("r1"))
        self.assertIsNone(self.rbac.get_permissions("r1"))

    def test_remove_nonexistent(self):
        self.assertFalse(self.rbac.remove_permissions("nope"))

    def test_list_roles(self):
        self.rbac.define_permissions("a", [Permission("bos://*", ["read"])])
        self.rbac.define_permissions("b", [Permission("bos://*", ["write"])])
        roles = self.rbac.list_roles()
        self.assertEqual(sorted(roles), ["a", "b"])


class TestAccessControl(unittest.TestCase):
    """check_access with exact and wildcard matching."""

    def setUp(self):
        self.rbac = RoleRBAC()
        self.rbac.define_permissions(
            "editor",
            [
                Permission("bos://memory/*", ["read", "write"]),
                Permission("bos://exec/run", ["execute"]),
            ],
        )

    def tearDown(self):
        self.rbac.close()

    def test_allowed_exact(self):
        d = self.rbac.check_access("editor", "bos://exec/run", "execute")
        self.assertTrue(d.allowed)

    def test_allowed_wildcard(self):
        d = self.rbac.check_access("editor", "bos://memory/write", "read")
        self.assertTrue(d.allowed)

    def test_denied_wrong_action(self):
        d = self.rbac.check_access("editor", "bos://exec/run", "admin")
        self.assertFalse(d.allowed)

    def test_denied_wrong_resource(self):
        d = self.rbac.check_access("editor", "bos://governance/approve", "read")
        self.assertFalse(d.allowed)

    def test_denied_unknown_role(self):
        d = self.rbac.check_access("ghost", "bos://exec/run", "execute")
        self.assertFalse(d.allowed)
        self.assertIn("not defined", d.reason)


class TestBudget(unittest.TestCase):
    """EU budget tracking and enforcement."""

    def setUp(self):
        self.rbac = RoleRBAC()
        self.rbac.define_permissions("worker", [Permission("bos://*", ["execute"])], max_eu=50.0)

    def tearDown(self):
        self.rbac.close()

    def test_check_budget_ok(self):
        d = self.rbac.check_budget("worker", 30.0)
        self.assertTrue(d.allowed)

    def test_check_budget_exceeded(self):
        self.rbac.record_spending("worker", 45.0)
        d = self.rbac.check_budget("worker", 10.0)
        self.assertFalse(d.allowed)
        self.assertIn("exceeded", d.reason.lower())

    def test_record_spending(self):
        remaining = self.rbac.record_spending("worker", 20.0)
        self.assertAlmostEqual(remaining, 30.0)

    def test_get_remaining_budget(self):
        self.rbac.record_spending("worker", 10.0)
        self.assertAlmostEqual(self.rbac.get_remaining_budget("worker"), 40.0)

    def test_reset_budget(self):
        self.rbac.record_spending("worker", 40.0)
        self.rbac.reset_budget("worker")
        self.assertAlmostEqual(self.rbac.get_remaining_budget("worker"), 50.0)

    def test_budget_unknown_role(self):
        d = self.rbac.check_budget("nope", 1.0)
        self.assertFalse(d.allowed)

    def test_remaining_budget_unknown_role(self):
        self.assertAlmostEqual(self.rbac.get_remaining_budget("nope"), 0.0)


class TestTimeWindow(unittest.TestCase):
    """Time-window constraints."""

    def setUp(self):
        self.rbac = RoleRBAC()

    def tearDown(self):
        self.rbac.close()

    def test_no_time_restriction(self):
        self.rbac.define_permissions("r1", [Permission("bos://*", ["read"])])
        d = self.rbac.check_time_window("r1")
        self.assertTrue(d.allowed)
        self.assertIn("No time restriction", d.reason)

    def test_within_window(self):
        import datetime

        current_h = datetime.datetime.now(datetime.UTC).hour
        start = current_h
        end = (current_h + 2) % 24
        self.rbac.define_permissions(
            "day", [Permission("bos://*", ["read"])], time_window=(start, end)
        )
        d = self.rbac.check_time_window("day")
        self.assertTrue(d.allowed)

    def test_outside_window(self):
        import datetime

        current_h = datetime.datetime.now(datetime.UTC).hour
        # Window that excludes current hour
        start = (current_h + 2) % 24
        end = (current_h + 4) % 24
        self.rbac.define_permissions(
            "night", [Permission("bos://*", ["read"])], time_window=(start, end)
        )
        d = self.rbac.check_time_window("night")
        self.assertFalse(d.allowed)

    def test_time_window_unknown_role(self):
        d = self.rbac.check_time_window("nope")
        self.assertFalse(d.allowed)


class TestAuditLog(unittest.TestCase):
    """Audit log persistence."""

    def setUp(self):
        self.rbac = RoleRBAC()
        self.rbac.define_permissions("viewer", [Permission("bos://data/*", ["read"])])

    def tearDown(self):
        self.rbac.close()

    def test_audit_entries_created(self):
        self.rbac.check_access("viewer", "bos://data/x", "read")
        self.rbac.check_access("viewer", "bos://exec/y", "write")
        log = self.rbac.get_audit_log()
        self.assertEqual(len(log), 2)

    def test_audit_filter_by_role(self):
        self.rbac.define_permissions("other", [Permission("bos://*", ["admin"])])
        self.rbac.check_access("viewer", "bos://data/x", "read")
        self.rbac.check_access("other", "bos://x", "admin")
        viewer_log = self.rbac.get_audit_log(role_id="viewer")
        self.assertEqual(len(viewer_log), 1)
        self.assertEqual(viewer_log[0].role_id, "viewer")

    def test_stats(self):
        self.rbac.check_access("viewer", "bos://data/x", "read")  # allowed
        self.rbac.check_access("viewer", "bos://exec/y", "write")  # denied
        stats = self.rbac.get_stats()
        self.assertEqual(stats["total_audit_entries"], 2)
        self.assertEqual(stats["allowed_count"], 1)
        self.assertEqual(stats["denied_count"], 1)


if __name__ == "__main__":
    unittest.main()
