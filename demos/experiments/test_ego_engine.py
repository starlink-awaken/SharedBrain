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
# Test Ego Engine ≡ Test
# 内涵 ≝ {Test, Ego, Engine}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, TestEgoEngine)}
# 功能 ⊢ {Test_Ego, Ego_Engine, Engine_Init}
# =============================================================================

import asyncio
import os
from contextlib import contextmanager
from unittest.mock import AsyncMock, patch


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


async def test_ego_engine():
    with _prime_token("test-ego-token"):
        from organs.D_Genesis.organs.ego_engine import ego_engine

        print("🚀 Testing Epoch Zeta: Autonomous Genesis (EgoEngine)...")

        # 我们拦截 task/spawn，以便观察 EgoEngine 生成的意图，而不真的启动复杂的编排
        with patch("nucleus.Z_Microkernel.organs.uri_router.URIRouter.call", new_callable=AsyncMock) as mock_call:

            mock_call.return_value = {"status": "success", "vision_id": "VIS-AUTO-123"}

            # 直接调用引擎绕过外层路由
            # --- 场景 1: 富足与空闲 (EXPLORE) ---
            print("\n[Scenario 1] High EU Balance (Abundance)")
            res1 = await ego_engine.spark(
                force=True,
                injected_state={"eu_balance": 300.0, "failed_tasks_count": 0}
            )
            print(f"  Motivation: {res1.get('motivation')}")
            print(f"  Generated Intent: {res1.get('intent')}")
            if res1.get('motivation') == 'EXPLORE':
                print("  ✅ SUCCESS: System chose to explore/optimize.")
            else:
                print("  ❌ FAILURE")

            # --- 场景 2: 贫穷 (SURVIVE) ---
            print("\n[Scenario 2] Low EU Balance (Scarcity)")
            res2 = await ego_engine.spark(
                force=True,
                injected_state={"eu_balance": 5.0, "failed_tasks_count": 0}
            )
            print(f"  Motivation: {res2.get('motivation')}")
            print(f"  Generated Intent: {res2.get('intent')}")
            if res2.get('motivation') == 'SURVIVE':
                print("  ✅ SUCCESS: System chose to survive/earn.")
            else:
                print("  ❌ FAILURE")

            # --- 场景 3: 创伤 (HEAL) ---
            print("\n[Scenario 3] High Failure Rate (Trauma)")
            res3 = await ego_engine.spark(
                force=True,
                injected_state={"eu_balance": 100.0, "failed_tasks_count": 10}
            )
            print(f"  Motivation: {res3.get('motivation')}")
            print(f"  Generated Intent: {res3.get('intent')}")
            if res3.get('motivation') == 'HEAL':
                print("  ✅ SUCCESS: System chose to heal/fix errors.")
            else:
                print("  ❌ FAILURE")

if __name__ == "__main__":
    asyncio.run(test_ego_engine())
