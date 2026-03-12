"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "Demo script to test the HitlWorker"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Hitl Worker Demo ≡ Worker
# 内涵 ≝ {Run, Hitl, Worker, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunHitlWorkerDemo)}
# 功能 ⊢ {Run_Hitl, Hitl_Worker, Worker_Init}
# =============================================================================
import os
import sys
import threading
import time

# Setup paths
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
sys.path.append(os.path.join(BOS_ROOT, "nucleus"))
sys.path.append(os.path.join(BOS_ROOT, "organs"))
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Execution/organs/engine"))

# Force DB paths to local to avoid SMB I/O errors with WAL mode
os.environ["BOS_REGISTRY_DB"] = os.path.join(BOS_ROOT, "registry.db")
os.environ["BOS_ROUTER_DB"] = os.path.join(BOS_ROOT, "messages.db")
os.environ["BOS_AGENT_QUOTA_BYTES"] = str(100 * 1024 * 1024 * 1024)

import builtins

from bos_agent_router_bridge import _ensure_db, agent_receive_envelopes, agent_send_envelope
from capability_registry import CapabilityRegistry
from hitl_worker import HitlWorker

from nucleus.interfaces.synapse import MessageEnvelope


def start_worker():
    worker = HitlWorker(
        agent_id="test_hitl_worker_01",
        persona="You are a human-in-the-loop gateway.",
        capabilities=["human.approval", "human.input"],
    )
    print(f"[*] Starting HitlWorker: {worker.agent_id}")
    # Mock input for testing
    builtins.input = lambda prompt="": "approve"

    worker.run()


if __name__ == "__main__":
    print("Initializing DBs...")
    _ensure_db()

    registry = CapabilityRegistry()
    registry.initialize()

    # Start worker in background
    worker_thread = threading.Thread(target=start_worker, daemon=True)
    worker_thread.start()

    # Wait for worker to register
    time.sleep(2)

    print("[*] Sending task to worker...")
    envelope = MessageEnvelope(
        source="hitl_demo_script",
        target="test_hitl_worker_01",
        type="COMMAND",
        payload={
            "summary": "Approve production deployment",
            "content": "Please review the deployment plan and type 'approve' to proceed.",
        },
        eu_budget=10.0,
    )
    msg_id = agent_send_envelope(envelope)

    print(f"[+] Task sent with ID: {msg_id}")
    print("[*] Waiting for reply...")

    # Poll for reply
    timeout = 120
    start_time = time.time()

    while time.time() - start_time < timeout:
        messages = agent_receive_envelopes(target="hitl_demo_script")
        for msg in messages:
            print(f"\n[+] Received reply from {msg.source}:")
            print(f"Summary: {msg.payload.get('summary')}")
            print(f"Content: {msg.payload.get('content')}")
            sys.exit(0)
        time.sleep(1)

    print("[-] Timeout waiting for reply.")
    sys.exit(1)
