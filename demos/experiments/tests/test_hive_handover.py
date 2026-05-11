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
# Test Hive Handover ≡ Test
# 内涵 ≝ {Test, Hive, Handover}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHiveHandover)}
# 功能 ⊢ {Test_Hive, Hive_Handover, Handover_Init}
# =============================================================================

import asyncio
import os
import sqlite3

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator


async def test_hive_handover():
    print("🚀 Testing Hive Symphony Handover (Phase Handover)...")

    # 模拟环境：使用测试数据库
    db_path = "data/db/organs/execution/test_hive.db"
    if os.path.exists(db_path): os.remove(db_path)

    orch = ArterialOrchestrator(db_path=db_path)

    # 1. 模拟收到一个接力棒 (Baton)
    # 场景：该愿景在原节点已完成 ANCHORING 和 SCAFFOLDING
    baton = {
        "vision_id": "VIS-HIVE-999",
        "content": "Create a galactic map",
        "phase": "IMPLEMENTATION", # 直接跳到实现阶段
        "context": {"plan": "Step 1: Scan stars, Step 2: Draw pixels"},
        "trace_id": "TRACE-HIVE-001"
    }

    print("  - Receiving Baton for VIS-HIVE-999 at phase IMPLEMENTATION...")
    result = await orch._handle_handover(baton)

    print(f"  - Handover Result: {result.get('status')}")

    # 等待一小会儿让异步任务启动
    await asyncio.sleep(2)

    # 2. 检查本地数据库状态
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM visions WHERE id = ?", ("VIS-HIVE-999",)).fetchone()
    conn.close()

    if row and row["current_phase"] in ("IMPLEMENTATION", "POLISHING", "COMPLETED"):
        print(f"✅ SUCCESS: Local node accepted handover and advanced to {row['current_phase']}!")
    else:
        print(f"❌ FAILURE: Local node stuck or failed to resume from Baton. Phase: {row['current_phase'] if row else 'None'}")

    if os.path.exists(db_path): os.remove(db_path)

if __name__ == "__main__":
    asyncio.run(test_hive_handover())
