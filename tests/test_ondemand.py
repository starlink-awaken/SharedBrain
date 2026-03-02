
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sys
import time

project_root = os.path.abspath('.')
sys.path.insert(0, os.path.join(project_root, 'organs', 'D-Execution', 'organs'))
sys.path.insert(0, os.path.join(project_root, 'nucleus'))

# Need capability_registry available
# Need bos_agent_router_bridge available
from agent_orchestrator import ArterialOrchestrator
from Z_Microkernel.organs.bos_agent_router_bridge import agent_receive

print("Starting Orchestrator to test On-Demand Spawning...")
orch = ArterialOrchestrator()
# Make sure registry is empty so it forces a dynamic spawn
orch._registry.initialize()
orch._registry._db.execute("DELETE FROM active_agents")
orch._registry._db.commit()

vid = orch.receive_vision("Just do some coding")
orch.decompose_vision(vid)
print("Dispatching (should trigger dynamic spawn)...")
orch.dispatch_tasks(vid)

print("Waiting 3 seconds to see if the dynamic worker starts, receives the task, and finishes...")
time.sleep(3)

print("Checking inbox for Orchestrator...")
res = agent_receive("Orchestrator")
for r in res:
    print(f"Reply: {r['summary']} - {r['content']}")

# Wait for dynamic worker to die
time.sleep(13)
print("Done.")
