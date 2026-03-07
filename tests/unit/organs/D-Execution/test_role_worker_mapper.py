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

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# ── 标准导入 ─────────────────────────────────────────────────

# 由于 conftest.py 已经配置了 sys.path，我们可以直接导入
try:
    from mapping.binding_strategies import OnDemandBinding
    from mapping.role_worker_mapper import RoleWorkerMapper
    from worker_abstraction import WorkerAbstract, WorkerType
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent.parent

    # nucleus/Z-Microkernel/organs
    microkernel_path = root_path / "nucleus/Z-Microkernel/organs"
    if str(microkernel_path) not in sys.path:
        sys.path.insert(0, str(microkernel_path))

    # organs/D-Execution/organs
    execution_path = root_path / "organs/D-Execution/organs"
    if str(execution_path) not in sys.path:
        sys.path.insert(0, str(execution_path))

    # organs/D-Execution/organs/mapping (for binding_strategies, worker_abstraction, worker_registry)
    mapping_path = root_path / "organs/D-Execution/organs/mapping"
    if str(mapping_path) not in sys.path:
        sys.path.insert(0, str(mapping_path))

    from mapping.binding_strategies import OnDemandBinding
    from mapping.role_worker_mapper import RoleWorkerMapper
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
