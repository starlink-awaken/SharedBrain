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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import logging
import os
import sys
import time

logging.basicConfig(level=logging.INFO)

project_root = os.path.abspath(".")
sys.path.insert(0, os.path.join(project_root, "organs", "D-Execution", "organs", "engine"))
sys.path.insert(0, os.path.join(project_root, "nucleus"))

import importlib

bridge = importlib.import_module("Z-Microkernel.organs.bos_agent_router_bridge")

from cli_avatar_worker import CliAvatarWorker

worker = CliAvatarWorker(
    worker_id="test_cli_worker_01",
    cli_command=["echo", "[Dummy CLI Output] Processing prompt:"],
    persona="Dummy Shell Executor",
    capabilities=["sys.shell", "test.dummy"],
)

worker.start()
time.sleep(1)

print("Sending Task...")
bridge.agent_send(
    source="TestMaster",
    target="test_cli_worker_01",
    phase=1,
    summary="Say hello via CLI",
    content="Can you run this task?",
)

time.sleep(5)
print("Checking Inbox...")
res = bridge.agent_receive("TestMaster")
for r in res:
    print(r)

worker.stop()
