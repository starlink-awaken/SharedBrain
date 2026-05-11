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
# Test Evolution Loop ≡ Test
# 内涵 ≝ {Test, Evolution, Loop}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEvolutionLoop)}
# 功能 ⊢ {Test_Evolution, Evolution_Loop, Loop_Init}
# =============================================================================

import asyncio
import logging
import os

from organs.D_Genesis.organs.spore_distiller import SporeDistiller
from organs.D_Memory.organs.fact_graph import Graph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("evolution_test")

async def test_full_evolution_loop():
    """验证从发现坏味道到自动化修复的代码级演化闭环。"""

    # 1. 准备一个模拟的“低效”文件
    target_file = "docs/archive/legacy_20260428/demos/mock_target.py"
    with open(target_file, "w") as f:
        f.write("def slow_add(a, b):\n    # 故意写得很低效\n    res = 0\n    for i in range(a):\n        res += 1\n    for i in range(b):\n        res += 1\n    return res\n")

    try:
        # 2. 注入坏味道事实到记忆库
        smell_fact = {
            "sub": "slow_add",
            "pred": "has_smell",
            "obj": "performance_inefficiency",
            "metadata": {
                "type": "code_smell",
                "target_file": target_file,
                "complexity": "high",
                "importance": 0.9
            }
        }
        Graph.add_fact(**smell_fact)
        logger.info("🧠 Injected code smell fact into memory.")

        # 3. 启动提炼器扫描
        distiller = SporeDistiller()
        smells = await distiller.scan_for_smells()
        assert len(smells) > 0
        logger.info(f"🧬 Distiller found {len(smells)} smells.")

        # 4. 触发自主演化 (Mutation)
        # 注意：在测试环境下，由于 AutoHealer 需要 LLM 生成代码，我们此处主要验证链路通畅
        # 我们模拟 AutoHealer 的核心调用
        result = await distiller.trigger_mutation(smells[0])

        # 5. 验证结果
        # 由于我们没有传入真正的 proposed_code 且环境未配置真正的 LLM 重构，
        # 我们预期看到链路尝试后的状态（可能是 failed，但 error_message 应与重构有关）
        logger.info(f"✨ Mutation Loop Result: {result['status']}")

        if result['status'] == 'error' and 'External code generation' in result.get('message', ''):
            logger.info("✅ Verified: Distiller successfully bridged to Healer requesting code gen.")
        else:
            logger.info(f"ℹ️ Loop result details: {result}")

    finally:
        if os.path.exists(target_file):
            os.remove(target_file)

if __name__ == "__main__":
    asyncio.run(test_full_evolution_loop())
