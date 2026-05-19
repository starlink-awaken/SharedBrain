from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Focused regressions for nucleus self-healer strategy execution.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Self Healer Engine ≡ Test
# 内涵 ≝ {Test, Self, Healer, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSelfHealerEngine)}
# 功能 ⊢ {Test_Self, Self_Healer, Healer_Init}
# =============================================================================



import sys
from types import ModuleType, SimpleNamespace

import pytest

from nucleus.Z_Microkernel.engine.self_healer import SelfHealer


class _DummyTrigger:
    def add_handler(self, _handler: object) -> None:
        return None


@pytest.mark.asyncio
async def test_self_healer_bubbles_unexpected_strategy_execution_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    forge_module = ModuleType("organs.D_Genesis.organs.evolution_forge")
    forge_module.global_forge = SimpleNamespace(
        analyze_and_propose_healing=lambda _score, _context: {
            "action": "AUTO_FIX_SQL_INDEX",
            "target": "fact_idx",
        }
    )

    fact_graph_module = ModuleType("organs.D_Memory.organs.fact_graph")

    class _Graph:
        @staticmethod
        def create_index(_target: str) -> bool:
            raise RuntimeError("index boom")

    fact_graph_module.Graph = _Graph

    monkeypatch.setitem(sys.modules, "organs.D_Genesis.organs.evolution_forge", forge_module)
    monkeypatch.setitem(sys.modules, "organs.D_Memory.organs.fact_graph", fact_graph_module)

    healer = SelfHealer(_DummyTrigger())

    with pytest.raises(RuntimeError, match="index boom"):
        await healer.heal(
            0.2,
            {"slo_report": [{"endpoint": "bos://memory/fact/write", "p99": 1501}]},
        )
