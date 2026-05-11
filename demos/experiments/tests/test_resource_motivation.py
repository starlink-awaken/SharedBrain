"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Resource Motivation ≡ Test
# 内涵 ≝ {Test, Resource, Motivation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestResourceMotivation)}
# 功能 ⊢ {Test_Resource, Resource_Motivation, Motivation_Init}
# =============================================================================

import asyncio
import os
from contextlib import contextmanager


@contextmanager
def _prime_token(value: str):
    previous = os.environ.get("BOS_PRIME_TOKEN")
    os.environ["BOS_PRIME_TOKEN"] = value
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("BOS_PRIME_TOKEN", None)
        else:
            os.environ["BOS_PRIME_TOKEN"] = previous


async def test_resource_motivation():
    with _prime_token("test-motivation-token"):
        from organs.D_Genesis.organs.ego_engine import ego_engine

        print("🚀 Testing Epoch Zeta: Resource-Driven Motivation (TRK-017)...")

        # 1. 向系统中制造一些“创伤 (FAILED 任务)”
        print("  - Injecting artificial trauma into FactGraph...")
        from organs.D_Memory.organs.fact_graph import get_graph
        graph = get_graph()
        graph.add_fact("TASK-DUMMY", "failed_with", "ERR-OOM")
        graph.add_fact("TASK-DUMMY", "failed_with", "ERR-TIMEOUT")
        graph.add_fact("TASK-DUMMY", "failed_with", "ERR-DISCONNECT")
        graph.add_fact("TASK-DUMMY", "failed_with", "ERR-UNKNOWN")

        # 2. 扣除一些 EU
        print("  - Consuming some EU to simulate load...")
        from organs.D_Economy.organs.energy_ledger import get_ledger
        ledger = get_ledger()
        ledger.deduct_eu("test-agent", "METABOLIC_TEST", 10.0)

        # 3. 让 EgoEngine 感知状态
        print("  - Activating EgoEngine Sensors...")
        state = await ego_engine._sense_state()

        print(f"  - Sensed EU Balance: {state.get('eu_balance')}")
        print(f"  - Sensed Failed Tasks: {state.get('failed_tasks_count')}")

        if state.get('failed_tasks_count') >= 4:
            print("✅ SUCCESS: Sensor successfully read FactGraph for trauma data!")
        else:
            print("❌ FAILURE: Sensor failed to read FactGraph.")

        # 4. 验证引擎能否由于创伤生成修复意图
        print("  - Triggering EgoEngine spark...")
        res = await ego_engine.spark(force=True) # 强制忽略冷却

        print(f"  - Generated Motivation: {res.get('motivation')}")
        if res.get('motivation') == "HEAL":
            print("✅ SUCCESS: System correctly felt the 'trauma' and decided to HEAL.")
        else:
            print("❌ FAILURE: Motivation mapping failed.")

if __name__ == "__main__":
    asyncio.run(test_resource_motivation())
