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

# Add D-Memory organs to path
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../organs/D-Memory/organs"))
)

from role_manager import RoleManager
from role_profile import RoleType


class TestRoleManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.test_dir, "test_roles_mgr.db")

        # Initialize schema
        schema_path = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__), "../../../../organs/D-Memory/data/schema/roles_schema.sql"
            )
        )
        with open(schema_path) as f:
            schema_sql = f.read()

        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.executescript(schema_sql)
        conn.close()

        self.manager = RoleManager(self.db_path)

        self.role_data = {
            "name": "Architect",
            "role_type": RoleType.ARCHITECT,
            "personality": {
                "traits": ["Rational"],
                "communication_style": "Direct",
                "decision_making": "Logic",
                "expertise_areas": ["System"],
                "work_style": "Deep",
            },
            "permissions": {
                "access_level": 9,
                "allowed_operations": ["all"],
                "resource_quota": {},
                "domain_access": ["all"],
            },
            "metadata": {"dept": "Core"},
        }

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_create_role(self):
        role_id = self.manager.create_role(**self.role_data)
        self.assertTrue(role_id.startswith("architect-"))

        # Check cache
        cached = self.manager.cache.get(role_id)
        self.assertIsNotNone(cached)
        self.assertEqual(cached.name, "Architect")

    def test_get_role(self):
        role_id = self.manager.create_role(**self.role_data)

        # From cache
        role1 = self.manager.get_role(role_id)
        self.assertIsNotNone(role1)

        # Clear cache and get from storage
        self.manager.cache.clear()
        role2 = self.manager.get_role(role_id)
        self.assertIsNotNone(role2)
        self.assertEqual(role1.role_id, role2.role_id)

    def test_update_role(self):
        role_id = self.manager.create_role(**self.role_data)

        updates = {"name": "Chief Architect"}
        success = self.manager.update_role(role_id, updates)
        self.assertTrue(success)

        role = self.manager.get_role(role_id)
        self.assertEqual(role.name, "Chief Architect")

        # Cache should be updated/invalidated
        # Since implementation does invalidate + put, it should be in cache
        cached = self.manager.cache.get(role_id)
        self.assertIsNotNone(cached)
        self.assertEqual(cached.name, "Chief Architect")

    def test_delete_role(self):
        role_id = self.manager.create_role(**self.role_data)

        success = self.manager.delete_role(role_id)
        self.assertTrue(success)

        # Cache should be cleared
        self.assertIsNone(self.manager.cache.get(role_id))

        # Storage should have it marked deleted
        role = self.manager.get_role(role_id)
        self.assertEqual(role.state.status, "deleted")

    def test_search_roles(self):
        self.manager.create_role(**self.role_data)
        self.manager.create_role(
            name="Developer",
            role_type=RoleType.DEVELOPER,
            personality=self.role_data["personality"],
            permissions=self.role_data["permissions"],
        )

        results = self.manager.search_roles("Arch")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Architect")


if __name__ == "__main__":
    unittest.main()
