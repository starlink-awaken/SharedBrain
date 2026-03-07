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

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../nucleus")))
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../nucleus/Z-Microkernel"))
)
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../../nucleus/Z-Microkernel/organs")
    )
)

from worker_abstraction import (
    WorkerAbstract,
    WorkerCapability,
    WorkerMetrics,
    WorkerStatus,
    WorkerType,
)
from worker_registry import WorkerRegistry


class MockWorker(WorkerAbstract):
    """Mock Worker for testing"""

    def __init__(self, worker_id: str, worker_type: WorkerType):
        super().__init__(worker_id, worker_type)
        self.initialized = False
        self.shutdown_called = False

        # Default capabilities
        self.capability = WorkerCapability(
            max_context_length=128000,
            supported_languages=["python", "typescript"],
            special_skills=[],
            performance_tier=5,
            cost_per_eu=0.01,
        )

        # Default metrics
        self.metrics = WorkerMetrics(
            cpu_usage=0.1,
            memory_usage=0.2,
            active_sessions=0,
            avg_response_time=0.5,
            error_rate=0.0,
            uptime=100.0,
        )

    def initialize(self) -> bool:
        self.initialized = True
        return True

    def shutdown(self) -> bool:
        self.shutdown_called = True
        return True

    def health_check(self) -> bool:
        return True

    def get_metrics(self) -> WorkerMetrics:
        return self.metrics

    def can_accept_role(self, role_profile) -> bool:
        # Simple mock logic
        return True


class TestWorkerAbstraction(unittest.TestCase):
    def setUp(self):
        self.worker = MockWorker("mock-001", WorkerType.CUSTOM)

    def test_initialization(self):
        self.assertEqual(self.worker.status, WorkerStatus.IDLE)
        self.assertEqual(self.worker.worker_type, WorkerType.CUSTOM)

    def test_load_score(self):
        # 0.1 * 0.4 + 0.2 * 0.3 + 0.0 * 0.3 = 0.04 + 0.06 = 0.1
        score = self.worker.get_load_score()
        self.assertAlmostEqual(score, 0.1)

        # Increase load
        self.worker.metrics.cpu_usage = 0.8
        self.worker.metrics.memory_usage = 0.8
        self.worker.metrics.active_sessions = 5
        # 0.8 * 0.4 + 0.8 * 0.3 + 0.5 * 0.3 = 0.32 + 0.24 + 0.15 = 0.71
        score = self.worker.get_load_score()
        self.assertAlmostEqual(score, 0.71)


class TestWorkerRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = WorkerRegistry()
        self.worker1 = MockWorker("w1", WorkerType.CLAUDE)
        self.worker2 = MockWorker("w2", WorkerType.GPT)

    def test_register_unregister(self):
        # Register
        success = self.registry.register(self.worker1)
        self.assertTrue(success)
        self.assertTrue(self.worker1.initialized)

        # Duplicate register
        with self.assertRaises(ValueError):
            self.registry.register(self.worker1)

        # Get
        retrieved = self.registry.get_worker("w1")
        self.assertEqual(retrieved, self.worker1)

        # Unregister
        success = self.registry.unregister("w1")
        self.assertTrue(success)
        self.assertTrue(self.worker1.shutdown_called)
        self.assertIsNone(self.registry.get_worker("w1"))

    def test_list_workers(self):
        self.registry.register(self.worker1)
        self.registry.register(self.worker2)

        all_workers = self.registry.list_workers()
        self.assertEqual(len(all_workers), 2)

        claude_workers = self.registry.list_workers(worker_type=WorkerType.CLAUDE)
        self.assertEqual(len(claude_workers), 1)
        self.assertEqual(claude_workers[0].worker_id, "w1")

    def test_find_available(self):
        self.registry.register(self.worker1)
        self.registry.register(self.worker2)

        # Mock role profile (any object works for our mock check)
        role = object()

        available = self.registry.find_available_workers(role)
        self.assertEqual(len(available), 2)

        # Set one to offline
        self.worker1.status = WorkerStatus.OFFLINE
        available = self.registry.find_available_workers(role)
        self.assertEqual(len(available), 1)
        self.assertEqual(available[0].worker_id, "w2")


if __name__ == "__main__":
    unittest.main()
