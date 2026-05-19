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
# Test Coordinator Alignment ≡ Test
# 内涵 ≝ {Test, Coordinator, Alignment}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCoordinatorAlignment)}
# 功能 ⊢ {Test_Coordinator, Coordinator_Alignment, Alignment_Init}
# =============================================================================


import pytest

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator


@pytest.mark.asyncio
async def test_coordinator_lists_new_tasks(tmp_path):
    """验证协调器是否能从 TaskStore 中读取并返回新任务列表。"""
    db_path = tmp_path / "aligned_execution.db"

    # 1. 初始化对齐后的组件
    orchestrator = ArterialOrchestrator(db_path=db_path)
    coordinator = ExecutionCoordinator(agent_orchestrator=orchestrator)

    # 2. 提交任务（这会进入 task_records 表）
    vision_id = orchestrator.receive_vision("A test for coordination")

    # 3. 通过协调器查询列表
    # 预期失败：目前 Coordinator 还在查旧表 visions
    result = await coordinator.call("bos://execution/task/list", {})

    assert result["status"] == "success"
    task_ids = [t["task_id"] for t in result["data"]]
    assert vision_id in task_ids
