from __future__ import annotations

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
# Test Singleton Leakage ≡ Test
# 内涵 ≝ {Test, Singleton, Leakage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSingletonLeakage)}
# 功能 ⊢ {Test_Singleton, Singleton_Leakage, Leakage_Init}
# =============================================================================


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
