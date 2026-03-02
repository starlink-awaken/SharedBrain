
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

project_root = os.path.abspath('.')
sys.path.insert(0, os.path.join(project_root, 'nucleus'))
sys.path.insert(0, os.path.join(project_root, 'organs'))
sys.path.insert(0, os.path.join(project_root, 'organs', 'D-Execution', 'organs', 'engine'))

import importlib

bridge = importlib.import_module('Z-Microkernel.organs.bos_agent_router_bridge')
from cli_avatar_worker import CliAvatarWorker

# Clean DB to ensure we don't read old messages
db_path = os.path.expanduser('~/.bos-mcp/messages.db')
if os.path.exists(db_path): os.remove(db_path)
bridge._ensure_db()

# Create a worker that wraps a command that sleeps for 5 seconds
worker = CliAvatarWorker(
    worker_id="test_starvation_01",
    cli_command=["sleep", "5"],
    persona="Lazy Coder",
    capabilities=["test"]
)
worker.start()
time.sleep(1)

print("--- Testing Normal Execution (Budget: 10 EU) ---")
bridge.agent_send(
    source="TestMaster", target="test_starvation_01", phase=1,
    summary="Do work", content="Task", constraints="{'budget': 10.0}"
)

# Wait for completion
time.sleep(6)
res = bridge.agent_receive("TestMaster")
for r in res:
    print(f"Reply: {r['content']}")
    bridge.agent_ack(r['id'])

print("\n--- Testing Starvation (Budget: 2 EU) ---")
bridge.agent_send(
    source="TestMaster", target="test_starvation_01", phase=2,
    summary="Do work", content="Task", constraints="{'budget': 2.0}"
)

# It should be killed after 2 seconds, not 5
time.sleep(4)
res = bridge.agent_receive("TestMaster")
for r in res:
    print(f"Reply: {r['content']}")
    bridge.agent_ack(r['id'])

worker.stop()
