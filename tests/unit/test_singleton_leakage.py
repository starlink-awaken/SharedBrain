from __future__ import annotations

from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker


class MockWorker(ISynapseWorker):
    def describe(self) -> AgentCard:
        return AgentCard(capabilities=["test"], cost_class="low", mode="active", max_eu_budget=100)

    def heartbeat(self):
        return {"healthy": True}

    def execute_task(self, task):
        pass

    def accept(self, task):
        return True


def test_leakage_step_1():
    registry = get_synapse_registry()
    registry.register(MockWorker(), worker_id="leaked_synapse")
    assert registry.get_synapse("leaked_synapse") is not None


def test_leakage_step_2():
    registry = get_synapse_registry()
    # If isolation works, this should be None (but it will fail and find the leaked one)
    assert registry.get_synapse("leaked_synapse") is None
