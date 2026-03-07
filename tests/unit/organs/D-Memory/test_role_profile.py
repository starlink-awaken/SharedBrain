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
import sys
import unittest
from datetime import datetime

# Add D-Memory organs to path
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../organs/D-Memory/organs"))
)

from role_profile import Permissions, Personality, RoleProfile, RoleState, RoleType


class TestRoleProfile(unittest.TestCase):
    def setUp(self):
        self.personality = Personality(
            traits=["Rational", "Strategic"],
            communication_style="Professional",
            decision_making="Data-driven",
            expertise_areas=["Architecture", "System Design"],
            work_style="Structured",
        )

        self.permissions = Permissions(
            access_level=9,
            allowed_operations=["read", "write", "execute"],
            resource_quota={"eu_daily": 10000},
            domain_access=["all"],
        )

        self.state = RoleState(
            current_task=None,
            active_worker=None,
            last_active=datetime.now(),
            session_count=0,
            status="idle",
        )

        self.profile = RoleProfile(
            role_id="architect-001",
            name="Chris",
            type=RoleType.ARCHITECT,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=self.personality,
            permissions=self.permissions,
            state=self.state,
            metadata={"department": "Engineering"},
        )

    def test_validation(self):
        self.assertTrue(self.profile.validate())

        # Test invalid access level
        self.profile.permissions.access_level = 11
        self.assertFalse(self.profile.validate())
        self.profile.permissions.access_level = 9  # Restore

        # Test missing name
        self.profile.name = ""
        self.assertFalse(self.profile.validate())

    def test_serialization(self):
        data = self.profile.to_dict()
        self.assertIsInstance(data, dict)
        self.assertEqual(data["role_id"], "architect-001")
        self.assertEqual(data["type"], "architect")
        self.assertEqual(data["personality"]["traits"], ["Rational", "Strategic"])

    def test_deserialization(self):
        data = self.profile.to_dict()
        new_profile = RoleProfile.from_dict(data)

        self.assertEqual(new_profile.role_id, self.profile.role_id)
        self.assertEqual(new_profile.type, self.profile.type)
        self.assertEqual(new_profile.personality.traits, self.profile.personality.traits)
        self.assertEqual(new_profile.created_at, self.profile.created_at)


if __name__ == "__main__":
    unittest.main()
