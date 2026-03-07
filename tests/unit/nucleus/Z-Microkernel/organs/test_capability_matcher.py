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

import importlib.util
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
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

# Load capability_matcher directly to avoid conflict with engine/capability_matcher.py
# (engine version has match(required_capability, available_workers) — different API)
_CM_PATH = BOS_ROOT / "organs/D-Execution/organs/capability_matcher.py"
_cm_spec = importlib.util.spec_from_file_location("_d_exec_capability_matcher", _CM_PATH)
_cm_mod = importlib.util.module_from_spec(_cm_spec)
_cm_spec.loader.exec_module(_cm_mod)
CapabilityMatcher = _cm_mod.CapabilityMatcher

from intent_particle import IntentParticle
from role_profile import Permissions, Personality, RoleProfile, RoleState, RoleType


class TestCapabilityMatcher(unittest.TestCase):
    def setUp(self):
        self.role_manager = MagicMock()
        self.matcher = CapabilityMatcher(self.role_manager)

        # Setup mock roles
        self.roles = [
            RoleProfile(
                role_id="architect-1",
                name="System Architect",
                type=RoleType.ARCHITECT,
                version="1.0.0",
                created_at=datetime.now(),
                updated_at=datetime.now(),
                personality=Personality(
                    traits=["logical"],
                    communication_style="direct",
                    decision_making="analytical",
                    expertise_areas=["infra.design", "security.audit"],
                    work_style="focused",
                ),
                permissions=Permissions(
                    access_level=10,
                    allowed_operations=["*"],
                    resource_quota={},
                    domain_access=["*"],
                ),
                state=RoleState(None, None, datetime.now(), 0, "active"),
            ),
            RoleProfile(
                role_id="developer-1",
                name="Backend Dev",
                type=RoleType.DEVELOPER,
                version="1.0.0",
                created_at=datetime.now(),
                updated_at=datetime.now(),
                personality=Personality(
                    traits=["efficient"],
                    communication_style="technical",
                    decision_making="pragmatic",
                    expertise_areas=["code.python", "db.sqlite"],
                    work_style="sprints",
                ),
                permissions=Permissions(
                    access_level=5,
                    allowed_operations=["read", "write"],
                    resource_quota={},
                    domain_access=["D-Execution"],
                ),
                state=RoleState(None, None, datetime.now(), 0, "active"),
            ),
        ]
        self.role_manager.list_roles.return_value = self.roles

    def test_match_exact_capability(self):
        """测试精确能力匹配"""
        particle = IntentParticle(
            intent="Design the infrastructure", required_capabilities=["infra.design"]
        )

        match = self.matcher.match(particle)
        self.assertIsNotNone(match)
        self.assertEqual(match.role_id, "architect-1")

    def test_match_multiple_capabilities(self):
        """测试多重能力匹配（必须全部满足）"""
        particle = IntentParticle(
            intent="Fix python database bug", required_capabilities=["code.python", "db.sqlite"]
        )

        match = self.matcher.match(particle)
        self.assertIsNotNone(match)
        self.assertEqual(match.role_id, "developer-1")

    def test_match_fails_if_unmet(self):
        """测试匹配失败情况"""
        particle = IntentParticle(intent="Unknown task", required_capabilities=["quantum.physics"])

        match = self.matcher.match(particle)
        self.assertIsNone(match)

    def test_match_by_glob(self):
        """测试通配符匹配"""
        particle = IntentParticle(intent="Audit something", required_capabilities=["security.*"])

        match = self.matcher.match(particle)
        self.assertIsNotNone(match)
        self.assertEqual(match.role_id, "architect-1")


if __name__ == "__main__":
    unittest.main()
