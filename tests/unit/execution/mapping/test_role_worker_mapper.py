import unittest
from datetime import datetime
from unittest.mock import MagicMock
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../nucleus')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../nucleus/Z-Microkernel')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../nucleus/Z-Microkernel/organs')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../organs/D-Execution/organs/mapping')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../organs/D-Memory/organs')))

from worker_abstraction import WorkerAbstract, WorkerType, WorkerStatus
from role_worker_mapper import RoleWorkerMapper
from binding_strategies import OnDemandBinding

class MockRoleManager:
    def get_role(self, role_id):
        role = MagicMock()
        role.role_id = role_id
        role.state = MagicMock()
        role.state.session_count = 0
        return role

    def update_role(self, role_id, updates):
        pass

class MockWorkerRegistry:
    def find_available_workers(self, role_profile):
        return []

    def get_worker(self, worker_id):
        return None

class MockWorker(WorkerAbstract):
    def initialize(self): return True
    def shutdown(self): return True
    def health_check(self): return True
    def get_metrics(self): return None
    def can_accept_role(self, role): return True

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

if __name__ == '__main__':
    unittest.main()
