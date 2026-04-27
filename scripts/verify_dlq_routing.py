import sys
import os
import time
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Execution.organs.engine.task_store import TaskStore, TaskRecord, TaskState

def main():
    print("📥 Verifying DLQ (Dead Letter Queue) Routing Logic...")
    
    db_path = "data/db/execution/tasks.db"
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
    print(f"   Simulating final execution failure...")
    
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
