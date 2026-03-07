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
base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
sys.path.append(base_path)
sys.path.append(os.path.join(base_path, "organs/D-Memory/organs"))
sys.path.append(os.path.join(base_path, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(base_path, "organs/D-Execution/organs/mapping"))
sys.path.append(os.path.join(base_path, "organs/D-Execution/organs/communication"))
sys.path.append(os.path.join(base_path, "organs/D-Immunity/organs"))

from binding_strategies import OnDemandBinding
from message_broker import MessageBroker
from permission_checker import RolePermissionManager
from role_manager import RoleManager, RoleType
from role_memory_manager import RoleMemoryManager
from role_message import RoleMessage
from role_permissions import Action, RolePolicy
from role_worker_mapper import RoleWorkerMapper
from worker_abstraction import WorkerAbstract, WorkerType
from worker_registry import WorkerRegistry


class MockWorker(WorkerAbstract):
    def initialize(self):
        return True

    def shutdown(self):
        return True

    def health_check(self):
        return True

    def get_metrics(self):
        return None

    def can_accept_role(self, role):
        return True

    def matches_capability(self, capability: str) -> bool:
        return True


class TestEndToEndRoleSystem(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()

        # 1. Setup DBs
        self.role_db = os.path.join(self.test_dir, "roles.db")
        self.memory_db = os.path.join(self.test_dir, "memory.db")
        self.perms_db = os.path.join(self.test_dir, "perms.db")

        # 2. Init Managers
        self.role_mgr = RoleManager(self.role_db)
        self.mem_mgr = RoleMemoryManager(self.memory_db)
        self.perm_mgr = RolePermissionManager(self.perms_db)

        # 3. Init Worker Registry & Mapper
        self.registry = WorkerRegistry()
        self.worker = MockWorker("worker-1", WorkerType.CLAUDE)
        self.registry.register(self.worker)

        self.mapper = RoleWorkerMapper(
            self.role_mgr, self.registry, OnDemandBinding(), self.mem_mgr
        )

        # 4. Init Message Broker
        self.broker = MessageBroker()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_full_lifecycle(self):
        # 1. Create Role
        role_id = self.role_mgr.create_role(
            name="Test Role",
            role_type=RoleType.DEVELOPER,
            personality={
                "traits": ["friendly"],
                "communication_style": "direct",
                "decision_making": "analytical",
                "expertise_areas": ["coding"],
                "work_style": "independent",
            },
            permissions={
                "access_level": 5,
                "allowed_operations": ["read", "write"],
                "resource_quota": {"cpu": 10},
                "domain_access": ["dev"],
            },
        )

        # 2. Define Permissions
        policy = RolePolicy(role_id=role_id)
        policy.add_permission(Action.READ.value, "memory:*")
        self.perm_mgr.save_policy(policy)

        # 3. Add Memory
        self.mem_mgr.add_episodic_memory(role_id, {"event": "born"})

        # 4. Role Login (Assume Role)
        session_id = self.mapper.assume_role(role_id)
        self.assertIsNotNone(session_id)

        # Verify Session & State
        role = self.role_mgr.get_role(role_id)
        self.assertEqual(role.state.active_worker, "worker-1")
        self.assertEqual(role.state.status, "active")

        # 5. Check Permissions during runtime
        allowed = self.perm_mgr.check_permission(role_id, Action.READ.value, "memory:episodic")
        self.assertTrue(allowed)

        denied = self.perm_mgr.check_permission(role_id, Action.WRITE.value, "system:kernel")
        self.assertFalse(denied)

        # 6. Communication
        self.broker.register_role(role_id)
        msg = RoleMessage.create(sender_id="system", target_id=role_id, content="Hello")
        self.broker.send(msg)

        received = self.broker.receive(role_id, timeout=0.1)
        self.assertIsNotNone(received)
        self.assertEqual(received.content, "Hello")

        # 7. Role Logout (Release Role)
        # Add some working memory to verify cleanup
        self.mem_mgr.add_working_memory(role_id, "transient data")

        self.mapper.release_role(session_id)

        # Verify Cleanup
        role = self.role_mgr.get_role(role_id)
        self.assertEqual(role.state.status, "idle")
        self.assertIsNone(role.state.active_worker)

        # Verify Working Memory Cleared
        context = self.mem_mgr.load_context(role_id)
        self.assertEqual(len(context.working_memory), 0)
        # Episodic should remain
        self.assertEqual(len(context.recent_episodic), 1)


if __name__ == "__main__":
    unittest.main()
