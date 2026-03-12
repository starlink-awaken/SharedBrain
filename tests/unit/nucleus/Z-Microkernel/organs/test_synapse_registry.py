#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Registry ≡ Test
# 内涵 ≝ {Test, Synapse, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseRegistry)}
# 功能 ⊢ {Test_Synapse, Synapse_Registry, Registry_Init}
# =============================================================================

"""
Tests for SynapseRegistry - Dynamic synapse registration and discovery
"""

import sys
import unittest
from pathlib import Path

# Setup paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "nucleus" / "interfaces"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus" / "Z-Microkernel" / "organs"))

from synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt
from synapse_registry import SynapseRegistry, SynapseStatus, get_synapse_registry


class MockSynapse(ISynapseWorker):
    """Mock synapse for testing"""

    def __init__(self, name: str, capabilities: list, cost_class: str, max_eu: float):
        self.name = name
        self._capabilities = capabilities
        self._cost_class = cost_class
        self._max_eu = max_eu
        self.task_count = 0

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self._capabilities,
            cost_class=self._cost_class,
            mode="active",
            max_eu_budget=self._max_eu,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        self.task_count += 1
        return Receipt(envelope_id=envelope.id, estimated_eu=10.0)

    def heartbeat(self) -> dict:
        return {"healthy": True, "tasks": self.task_count}


class TestSynapseRegistry(unittest.TestCase):
    """Test SynapseRegistry functionality"""

    def setUp(self):
        """Set up test registry with in-memory database"""
        self.registry = SynapseRegistry(db_path=":memory:")

        # Create test synapses
        self.llm_synapse = MockSynapse("llm_1", ["llm", "text_generation"], "low", 50.0)
        self.code_synapse = MockSynapse("code_1", ["llm", "code"], "medium", 200.0)
        self.external_synapse = MockSynapse("external_1", ["cli", "external"], "high", 500.0)

    def test_register_synapse(self):
        """Test synapse registration"""
        synapse_id = self.registry.register(self.llm_synapse)

        self.assertIsNotNone(synapse_id)
        self.assertTrue(synapse_id.startswith("syn_low_"))

        # Verify it's in the registry
        record = self.registry.get_synapse(synapse_id)
        self.assertIsNotNone(record)
        self.assertEqual(record.agent_card.cost_class, "low")

    def test_unregister_synapse(self):
        """Test synapse unregistration"""
        synapse_id = self.registry.register(self.llm_synapse)

        # Unregister
        result = self.registry.unregister(synapse_id)
        self.assertTrue(result)

        # Verify it's gone
        record = self.registry.get_synapse(synapse_id)
        self.assertIsNone(record)

    def test_discover_by_cost_class(self):
        """Test discovery by cost class"""
        self.registry.register(self.llm_synapse)
        self.registry.register(self.code_synapse)
        self.registry.register(self.external_synapse)

        # Discover low cost synapses
        low_cost = self.registry.discover(cost_class="low")
        self.assertEqual(len(low_cost), 1)
        self.assertEqual(low_cost[0].agent_card.cost_class, "low")

        # Discover all
        all_synapses = self.registry.discover()
        self.assertEqual(len(all_synapses), 3)

    def test_discover_by_capabilities(self):
        """Test discovery by required capabilities"""
        self.registry.register(self.llm_synapse)
        self.registry.register(self.code_synapse)

        # Discover with code capability
        code_capable = self.registry.discover(required_capabilities=["code"])
        self.assertEqual(len(code_capable), 1)
        self.assertIn("code", code_capable[0].agent_card.capabilities)

        # Discover with multiple capabilities
        multi_capable = self.registry.discover(required_capabilities=["llm"])
        self.assertEqual(len(multi_capable), 2)

    def test_discover_by_eu_budget(self):
        """Test discovery by EU budget"""
        self.registry.register(self.llm_synapse)  # max 50
        self.registry.register(self.code_synapse)  # max 200
        self.registry.register(self.external_synapse)  # max 500

        # Need at least 100 EU
        high_budget = self.registry.discover(min_eu_budget=100)
        self.assertEqual(len(high_budget), 2)

        # Need at least 300 EU
        very_high = self.registry.discover(min_eu_budget=300)
        self.assertEqual(len(very_high), 1)

    def test_select_for_task(self):
        """Test task-specific synapse selection"""
        self.registry.register(self.llm_synapse)
        self.registry.register(self.code_synapse)
        self.registry.register(self.external_synapse)

        # Cost optimized strategy
        selected = self.registry.select_for_task(
            task_type="query", eu_budget=50, strategy="cost_optimized"
        )
        self.assertIsNotNone(selected)
        self.assertEqual(selected.agent_card.cost_class, "low")

        # Performance strategy
        selected = self.registry.select_for_task(
            task_type="complex_task", eu_budget=400, strategy="performance"
        )
        self.assertIsNotNone(selected)
        self.assertEqual(selected.agent_card.cost_class, "high")

    def test_health_check(self):
        """Test health checking"""
        synapse_id = self.registry.register(self.llm_synapse)

        # Should be healthy initially
        is_healthy = self.registry.check_health(synapse_id)
        self.assertTrue(is_healthy)

        record = self.registry.get_synapse(synapse_id)
        self.assertEqual(record.status, SynapseStatus.HEALTHY)

    def test_list_synapses(self):
        """Test listing all synapses"""
        self.registry.register(self.llm_synapse)
        self.registry.register(self.code_synapse)

        synapses = self.registry.list_synapses()
        self.assertEqual(len(synapses), 2)

        # Check structure
        for s in synapses:
            self.assertIn("synapse_id", s)
            self.assertIn("capabilities", s)
            self.assertIn("cost_class", s)

    def test_record_task_result(self):
        """Test task result recording"""
        synapse_id = self.registry.register(self.llm_synapse)

        # Record successful task
        self.registry.record_task_result(synapse_id, success=True)

        record = self.registry.get_synapse(synapse_id)
        self.assertEqual(record.total_tasks, 1)
        self.assertEqual(record.failed_tasks, 0)

        # Record failed task
        self.registry.record_task_result(synapse_id, success=False)
        self.assertEqual(record.total_tasks, 2)
        self.assertEqual(record.failed_tasks, 1)


class TestGlobalRegistry(unittest.TestCase):
    """Test global registry singleton"""

    def test_singleton(self):
        """Test that get_synapse_registry returns singleton"""
        reg1 = get_synapse_registry(db_path=":memory:")
        reg2 = get_synapse_registry(db_path=":memory:")

        # Should be the same instance
        self.assertIs(reg1, reg2)


if __name__ == "__main__":
    unittest.main()
