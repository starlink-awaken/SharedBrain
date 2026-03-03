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
from unittest.mock import MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../nucleus")))
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../nucleus/Z-Microkernel"))
)
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../nucleus/Z-Microkernel/organs")
    )
)
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../organs/D-Execution/organs/mapping")
    )
)
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../organs/D-Memory/organs"))
)

from binding_strategies import OnDemandBinding
from role_worker_mapper import RoleWorkerMapper
from worker_abstraction import WorkerAbstract, WorkerType


class MockRoleManager:
    def get_role(self, role_id):
        role = MagicMock()
        role.role_id = role_id
        role.state = MagicMock()
        role.state.session_count = 0
        role.permissions = {}
        return role

    def update_role(self, role_id, updates):
        pass


class MockWorkerRegistry:
    def find_available_workers(self, role_profile):
        return []

    def get_worker(self, worker_id):
        return None

    def update_worker_status(self, worker_id, status):
        pass


class MockWorker(WorkerAbstract):
    def __init__(self, worker_id, worker_type):
        super().__init__(worker_id, worker_type)
        self.instance_id = worker_id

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


class TestRoleWorkerMapper(unittest.TestCase):
    def setUp(self):
        self.role_manager = MockRoleManager()
        self.worker_registry = MockWorkerRegistry()
        self.strategy = OnDemandBinding()
        self.mapper = RoleWorkerMapper(self.role_manager, self.worker_registry, self.strategy)

        self.worker = MockWorker("w1", WorkerType.CLAUDE)

    def test_assume_role_success(self):
        # Mock finding workers
        self.worker_registry.find_available_workers = MagicMock(return_value=[self.worker])

        session_id = self.mapper.assume_role("role-1")
        self.assertIsNotNone(session_id)
        self.assertIn(session_id, self.mapper._sessions)

        session = self.mapper._sessions[session_id]
        self.assertEqual(session.role_id, "role-1")
        self.assertEqual(session.worker_id, "w1")

    def test_release_role(self):
        # Setup session manually
        self.worker_registry.find_available_workers = MagicMock(return_value=[self.worker])
        session_id = self.mapper.assume_role("role-1")

        # Release
        success = self.mapper.release_role(session_id)
        self.assertTrue(success)
        self.assertNotIn(session_id, self.mapper._sessions)


if __name__ == "__main__":
    unittest.main()
