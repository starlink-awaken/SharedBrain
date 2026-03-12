"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "Demo script to test the InternalLlmWorker"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Internal Llm Worker Demo ≡ Worker
# 内涵 ≝ {Run, Internal, Llm, Worker, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunInternalLlmWorkerDemo)}
# 功能 ⊢ {Run_Internal, Internal_Llm, Llm_Init}
# =============================================================================
import os
import sys
import threading
import time

# Setup paths
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
os.environ["BOS_AGENT_QUOTA_BYTES"] = str(100 * 1024 * 1024 * 1024)  # 100GB to avoid symlink issues
sys.path.append(os.path.join(BOS_ROOT, "nucleus"))
sys.path.append(os.path.join(BOS_ROOT, "organs"))
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Execution/organs/engine"))

# Force DB paths to local to avoid SMB I/O errors with WAL mode
os.environ["BOS_REGISTRY_DB"] = os.path.join(BOS_ROOT, "registry.db")
os.environ["BOS_ROUTER_DB"] = os.path.join(BOS_ROOT, "messages.db")

from bos_agent_router_bridge import _ensure_db, agent_receive_envelopes, agent_send_envelope
from capability_registry import CapabilityRegistry
from internal_llm_worker import InternalLlmWorker

from nucleus.interfaces.synapse import MessageEnvelope


def start_worker():
    worker = InternalLlmWorker(
        agent_id="test_llm_worker_01",
        persona="You are a helpful internal AI assistant.",
        capabilities=["text.process", "code.review"],
    )
    print(f"[*] Starting InternalLlmWorker: {worker.agent_id}")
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
        source="demo_script",
        target="test_llm_worker_01",
        type="COMMAND",
        payload={
            "summary": "Test the LLM connection",
            "content": "Please reply with 'Hello from InternalLlmWorker!'",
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
        messages = agent_receive_envelopes(target="demo_script")
        for msg in messages:
            print(f"\n[+] Received reply from {msg.source}:")
            print(f"Summary: {msg.payload.get('summary')}")
            print(f"Content: {msg.payload.get('content')}")
            sys.exit(0)
        time.sleep(1)

    print("[-] Timeout waiting for reply.")
    sys.exit(1)
