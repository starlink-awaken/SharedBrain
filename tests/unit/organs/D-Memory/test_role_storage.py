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
from datetime import datetime

# Add D-Memory organs to path
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../organs/D-Memory/organs"))
)

from role_profile import Permissions, Personality, RoleProfile, RoleState, RoleType
from role_storage import DuplicateRoleError, RoleStorage


class TestRoleStorage(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for the database
        self.test_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.test_dir, "test_roles.db")

        # Initialize storage
        self.storage = RoleStorage(self.db_path)

        # Create schema manually since we don't have the migration script hooked up in the class
        # But we can use the schema file
        root_dir = os.environ.get("BOS_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
        schema_path = os.path.join(root_dir, "organs/D-Memory/data/schema/roles_schema.sql")

        with open(schema_path) as f:
            schema_sql = f.read()

        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.executescript(schema_sql)
        conn.close()

        # Setup a sample profile
        self.personality = Personality(
            traits=["Rational"],
            communication_style="Direct",
            decision_making="Logic",
            expertise_areas=["Code"],
            work_style="Fast",
        )
        self.permissions = Permissions(
            access_level=5, allowed_operations=["read"], resource_quota={}, domain_access=["all"]
        )
        self.state = RoleState(
            current_task=None,
            active_worker=None,
            last_active=datetime.now(),
            session_count=0,
            status="active",
        )
        self.profile = RoleProfile(
            role_id="dev-001",
            name="Developer",
            type=RoleType.DEVELOPER,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=self.personality,
            permissions=self.permissions,
            state=self.state,
            metadata={},
        )

    def tearDown(self):
        # Clean up the temporary directory
        shutil.rmtree(self.test_dir)

    def test_create_and_get(self):
        role_id = self.storage.create(self.profile)
        self.assertEqual(role_id, "dev-001")

        retrieved = self.storage.get("dev-001")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "Developer")
        self.assertEqual(retrieved.type, RoleType.DEVELOPER)

    def test_duplicate_create(self):
        self.storage.create(self.profile)
        with self.assertRaises(DuplicateRoleError):
            self.storage.create(self.profile)

    def test_update(self):
        self.storage.create(self.profile)

        # Modify
        self.profile.name = "Senior Developer"
        updated = self.storage.update(self.profile)
        self.assertTrue(updated)

        # Verify
        retrieved = self.storage.get("dev-001")
        self.assertEqual(retrieved.name, "Senior Developer")

    def test_delete(self):
        self.storage.create(self.profile)

        deleted = self.storage.delete("dev-001")
        self.assertTrue(deleted)

        # Should still exist but be marked deleted
        # (Though get() might filter it out? No, get() returns it currently)
        retrieved = self.storage.get("dev-001")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.state.status, "deleted")

        # Check list filtering
        active_roles = self.storage.list_roles(status="active")
        self.assertEqual(len(active_roles), 0)

        deleted_roles = self.storage.list_roles(status="deleted")
        self.assertEqual(len(deleted_roles), 1)


if __name__ == "__main__":
    unittest.main()
