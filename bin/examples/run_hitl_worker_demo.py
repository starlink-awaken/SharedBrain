from __future__ import annotations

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


if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.examples.run_hitl_worker_demo", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Hitl Worker Demo ≡ Worker
# 内涵 ≝ {Run, Hitl, Worker, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunHitlWorkerDemo)}
# 功能 ⊢ {Run_Hitl, Hitl_Worker, Worker_Init}
# =============================================================================
import builtins
import os
import threading
import time

from bin.examples.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    _ensure_db,
    agent_receive_envelopes,
    agent_send_envelope,
)
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Execution.organs.engine.hitl_worker import HitlWorker


def _configure_runtime_env() -> None:
    bos_root = str(ensure_project_root_on_sys_path())
    os.environ["BOS_ROOT"] = bos_root
    os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
    os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))
    os.environ["BOS_AGENT_QUOTA_BYTES"] = str(100 * 1024 * 1024 * 1024)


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
    _configure_runtime_env()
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
