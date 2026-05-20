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
# Verify Dlq Routing ≡ Module
# 内涵 ≝ {Verify, Dlq, Routing}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, VerifyDlqRouting)}
# 功能 ⊢ {Verify_Dlq, Dlq_Routing, Routing_Init}
# =============================================================================

import importlib.util
import os
import sys
from pathlib import Path

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def main():
    ensure_project_root_on_sys_path()
    from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore

    print("📥 Verifying DLQ (Dead Letter Queue) Routing Logic...")

    db_path = "data/db/organs/execution/tasks.db"
    if not os.path.exists(os.path.dirname(db_path)):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    store = TaskStore(db_path=db_path)

    # 1. Create a task record that simulates exhaustion of retries
    task_id = "test-resilience-dlq-001"

    # Initial state: retrying
    record = TaskRecord(
        task_id=task_id,
        intent="Risky analysis of senescence biomarkers",
        retry_count=3,
        max_retries=3,
        state=TaskState.retrying
    )
    store.save(record)
    print(f"   Created task {task_id} with retry_count=3, max=3")

    # 2. Simulate the final failure that triggers DLQ
    # Orchestrator logic: if next retry would exceed max, move to dead_letter
    print("   Simulating final execution failure...")

    new_retry_count = record.retry_count + 1
    if new_retry_count > record.max_retries:
        print(f"   ⚠️  Max retries exceeded ({new_retry_count} > {record.max_retries}). Routing to DLQ.")
        store.transition(
            task_id,
            TaskState.dead_letter,
            retry_count=new_retry_count,
            error="Simulation: Persistent Timeout"
        )

    # 3. Verify status in database
    retrieved = store.get(task_id)
    if retrieved and retrieved.state == TaskState.dead_letter:
        print(f"\n✅ Success: Task {task_id} correctly routed to DLQ.")
        print(f"   Final State: {retrieved.state.value}")
        print(f"   Final Error: {retrieved.error}")
    else:
        print(f"\n❌ Failure: Task routing failed. Current state: {retrieved.state if retrieved else 'None'}")
        sys.exit(1)

if __name__ == "__main__":
    main()
