"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "Demo script to test the SensorWorker"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.examples.run_sensor_worker_demo", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run Sensor Worker Demo ≡ Worker
# 内涵 ≝ {Run, Sensor, Worker, Demo}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunSensorWorkerDemo)}
# 功能 ⊢ {Run_Sensor, Sensor_Worker, Worker_Init}
# =============================================================================
import os
import threading
import time

from bin.examples.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    _ensure_db,
    agent_receive_envelopes,
)
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Execution.organs.engine.sensor_worker import SensorWorker

BOS_ROOT = str(ensure_project_root_on_sys_path())

os.environ["BOS_ROOT"] = BOS_ROOT
os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))

WATCH_DIR = os.path.join(BOS_ROOT, "tmp", "sensor_watch")


def start_worker():
    worker = SensorWorker(
        agent_id="test_sensor_01",
        persona="You are a file system sensor.",
        capabilities=["sensor.fs"],
        watch_dir=WATCH_DIR,
    )
    print(f"[*] Starting SensorWorker: {worker.agent_id}")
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

    print(f"[*] Creating a trigger file in {WATCH_DIR}...")
    os.makedirs(WATCH_DIR, exist_ok=True)
    with open(os.path.join(WATCH_DIR, "trigger.txt"), "w") as f:
        f.write("This is a test event from the sensor.")

    print("[*] Waiting for EVENT envelope from sensor...")

    # Poll for EVENT
    timeout = 10
    start_time = time.time()

    while time.time() - start_time < timeout:
        # The sensor sends EVENT to "Orchestrator"
        messages = agent_receive_envelopes(target="Orchestrator")
        for msg in messages:
            if msg.type == "EVENT":
                print(f"\n[+] Received EVENT from {msg.source}:")
                print(f"Payload: {msg.payload}")

                # Cleanup
                os.remove(os.path.join(WATCH_DIR, "trigger.txt"))
                sys.exit(0)
        time.sleep(1)

    print("[-] Timeout waiting for EVENT.")
    sys.exit(1)
