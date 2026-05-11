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
# Test Pulse Archetype ≡ Test
# 内涵 ≝ {Test, Pulse, Archetype}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPulseArchetype)}
# 功能 ⊢ {Test_Pulse, Pulse_Archetype, Archetype_Init}
# =============================================================================

import asyncio

from nucleus.Z_Spore.init.base_membrane import _TRACE_CONTEXT
from organs.D_Execution.organs.tool_dispatcher import Dispatcher


async def test_archetype_inheritance():
    print("🧪 Testing Eternal Pulse Archetype Inheritance...")

    # 模拟追踪上下文
    trace_id = "GENESIS-EVO-999"
    token = _TRACE_CONTEXT.set({"trace_id": trace_id, "origin_uri": "bos://test"})

    try:
        # Dispatcher 是一个单例实例，不是类
        d = Dispatcher

        # 验证新方法是否可用
        inherited_trace = d.get_trace_id()
        print(f"  - Trace ID from Organ: {inherited_trace}")

        if inherited_trace == trace_id:
            print("✅ SUCCESS: Pulse Archetype successfully inherited!")
        else:
            print("❌ FAILURE: Trace ID mismatch or method not found.")

    finally:
        _TRACE_CONTEXT.reset(token)

if __name__ == "__main__":
    asyncio.run(test_archetype_inheritance())
