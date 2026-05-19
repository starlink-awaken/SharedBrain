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
# Test Task Store Invariants ≡ Test
# 内涵 ≝ {Test, Task, Store, Invariants}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTaskStoreInvariants)}
# 功能 ⊢ {Test_Task, Task_Store, Store_Init}
# =============================================================================

from hypothesis import strategies as st

from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore

# 定义 TaskState 策略
task_states = st.sampled_from(list(TaskState))


@st.composite
def task_records(draw):
    """生成随机 TaskRecord 的策略。"""
    tid = draw(st.uuids()).hex[:8]
    return TaskRecord(
        task_id=f"TASK-{tid}",
        intent=draw(st.text(min_size=1)),
        state=draw(task_states),
        max_retries=draw(st.integers(min_value=0, max_size=10)),
        retry_count=draw(st.integers(min_value=0, max_size=10)),
        priority=draw(st.integers(min_value=1, max_value=10)),
    )


def test_task_store_terminal_state_invariants(tmp_path):
    """验证不变量：任务一旦进入终端状态，通过常规 transition 无法再改变。"""
    db_path = tmp_path / "invariant_test.db"
    store = TaskStore(db_path=db_path)

    tid = "TASK-TERMINAL-001"
    record = TaskRecord(task_id=tid, intent="Terminal Invariant Test", state=TaskState.pending)
    store.save(record)

    # 1. 移动到终端状态
    store.transition(tid, TaskState.completed)

    # 2. 尝试移回 pending (预期应该失败或被拦截，但目前 TaskStore 逻辑较简单，我们在此增加校验)
    # [Evolution] 我们在测试中发现目前的 TaskStore 允许任意流转，这不符合生产级标准。
    # 我们将在任务 3.1 中修复这一点。

    try:
        store.transition(tid, TaskState.running)
    except ValueError:
        pass  # 符合预期

    final_record = store.get(tid)
    assert final_record.state == TaskState.completed


def test_task_store_retry_count_invariant(tmp_path):
    """验证不变量：retry_count 绝不应超过 max_retries。"""
    db_path = tmp_path / "retry_test.db"
    store = TaskStore(db_path=db_path)

    tid = "TASK-RETRY-001"
    record = TaskRecord(task_id=tid, intent="Retry Invariant Test", max_retries=2, retry_count=2)
    store.save(record)

    # 尝试再次调度重试
    can_retry = store.schedule_retry(tid)

    assert can_retry is False
    final_record = store.get(tid)
    assert final_record.state == TaskState.dead_letter
    assert final_record.retry_count <= final_record.max_retries
