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
# Test Self Healing ≡ Test
# 内涵 ≝ {Test, Self, Healing}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSelfHealing)}
# 功能 ⊢ {Test_Self, Self_Healing, Healing_Init}
# =============================================================================

import asyncio
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.engine.health_trigger import HealthThresholdTrigger
from nucleus.Z_Microkernel.engine.self_healer import SelfHealer

# [PB-5] Set BOS_ROOT
PROJECT_ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(PROJECT_ROOT))


@pytest.mark.asyncio
async def test_self_healing_flow():
    """
    Test the integrated self-healing flow.
    """
    # 1. Setup trigger with very high threshold to ensure it triggers
    trigger = HealthThresholdTrigger(threshold=1.0, check_interval=0.1)
    _ = SelfHealer(trigger)

    # 2. Add a spy handler to verify execution
    spy_called = False

    def spy(score, context):
        nonlocal spy_called
        spy_called = True

    trigger.add_handler(spy)

    # 3. Start monitoring for a short time
    monitoring_task = asyncio.create_task(trigger.start())
    await asyncio.sleep(0.5)
    trigger.stop()
    monitoring_task.cancel()

    assert spy_called, "Self-healer handler should have been triggered"
    print("\n[SelfHealer] Test passed: integrated flow verified.")


if __name__ == "__main__":
    asyncio.run(test_self_healing_flow())
