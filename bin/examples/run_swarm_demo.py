#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for run_swarm_demo.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================
import os
import sqlite3
import sys
import time
import uuid

# Ensure the root of the project is in the path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, os.path.join(project_root, "nucleus"))
sys.path.insert(0, os.path.join(project_root, "nucleus/Z-Microkernel/organs"))

try:
    import bos_agent_router_bridge

    agent_send = bos_agent_router_bridge.agent_send
    agent_receive = bos_agent_router_bridge.agent_receive
    agent_ack = bos_agent_router_bridge.agent_ack
    DB_PATH = bos_agent_router_bridge.DB_PATH
except Exception as e:  # noqa: BLE001
    print(f"Failed to import routing bridge: {e}")
    sys.exit(1)


def setup_db():
    """Ensure the SQLite DB and table exist for the demo."""
    # We use the path defined in the bridge to ensure consistency
    db_path = DB_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    # We don't remove the DB to avoid breaking running system
    # if os.path.exists(db_path):
    #    os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            source TEXT,
            target TEXT,
            phase INTEGER,
            summary TEXT,
            content TEXT,
            constraints TEXT,
            status TEXT,
            created_at REAL
        )
    """
    )
    conn.commit()
    conn.close()
    print(f"Cleaned up and initialized message DB at {db_path}")


def print_step(title):
    print(f"\n{'=' * 50}")
    print(f"[{time.strftime('%H:%M:%S')}] {title}")
    print(f"{'=' * 50}")


def simulate_passive_worker(role_name, required_phase):
    print(f"[{role_name}] Online and waiting for Phase {required_phase} tasks...")
    # Polling slightly to ensure message is available
    time.sleep(0.5)
    messages = agent_receive(target=role_name)

    if messages:
        for msg in messages:
            print(f"[{role_name}] Received task: {msg['summary']}")
            print(f"[{role_name}] Executing logic for Phase {required_phase}...")
            time.sleep(1)  # Thinking...

            # Ack the message
            agent_ack(msg["id"])

            # Simulate worker sending result back to the Master
            result_msg = f"Phase {required_phase} completed. Output ready."
            agent_send(
                source=role_name,
                target="Sisyphus",
                phase=required_phase,
                summary=f"{role_name} Output",
                content=result_msg,
            )
            print(f"[{role_name}] Sent results back to Master.")
    else:
        print(f"[{role_name}] No messages received.")


def main():
    print_step("INIT: Microkernel & Registry Setup")
    print("Starting B-OS Swarm Mode Simulation...")
    setup_db()

    # 1. Passive Workers come online
    print_step("1. PASSIVE WORKERS ONLINE")
    print("Worker [w-001] booting up... Binding to Role: Rhodes (Architect)")
    print("Worker [w-002] booting up... Binding to Role: CodeSmith (Executor)")

    # 2. Master logs in (Possession)
    print_step("2. AVATAR LOGIN (POSSESSION MODE)")
    print("OpenCode Session Initialized.")
    master_id = "Sisyphus"
    print(f"Binding process to Master Role: {master_id}")
    print(
        f"[{master_id}] Logged in successfully. Inheriting traits, permissions, and memory constraints."
    )

    # 3. Project Creation & Discovery
    print_step("3. Sisyphus: Project Initialization & Discovery")
    task_id = str(uuid.uuid4())[:8]
    print(f"[{master_id}] Created new Workspace for Task: {task_id}")
    print(f"[{master_id}] Discovered workers: Rhodes, CodeSmith. Assembling Implementation Group.")

    # 4. Orchestrating Symphony Phase 1 (Anchoring)
    print_step("4. Sisyphus: Dispatching Phase 1 (Anchoring) to Rhodes")
    msg_id_1 = agent_send(
        source=master_id,
        target="Rhodes",
        phase=1,
        summary="Design system architecture",
        content="Please design the database schema for the new user module.",
    )
    print(f"[{master_id}] Message sent. ID: {msg_id_1}")

    # Rhodes processes it
    print_step("4.1 Worker processing: Rhodes")
    simulate_passive_worker("Rhodes", 1)

    # 5. Sisyphus collects results and dispatches Phase 2
    print_step("5. Sisyphus: Collecting Phase 1 results & Dispatching Phase 2 (Scaffolding)")
    time.sleep(0.5)
    responses = agent_receive(target=master_id)
    for r in responses:
        print(f"[{master_id}] Inbox Message: {r['summary']} - {r['content']}")
        agent_ack(r["id"])

    print(f"[{master_id}] Reviewing architecture... Approved. Sending to CodeSmith.")
    msg_id_2 = agent_send(
        source=master_id,
        target="CodeSmith",
        phase=2,
        summary="Implement architecture",
        content="Here is the schema from Rhodes. Please write the SQL setup scripts.",
    )
    print(f"[{master_id}] Message sent. ID: {msg_id_2}")

    # CodeSmith processes it
    print_step("5.1 Worker processing: CodeSmith")
    simulate_passive_worker("CodeSmith", 2)

    # 6. Sisyphus finalizes the project
    print_step("6. Sisyphus: Project Completion")
    time.sleep(0.5)
    final_responses = agent_receive(target=master_id)
    for r in final_responses:
        print(f"[{master_id}] Inbox Message: {r['summary']} - {r['content']}")
        agent_ack(r["id"])

    print(f"[{master_id}] All phases complete. Closing Workspace {task_id}.")


if __name__ == "__main__":
    main()
