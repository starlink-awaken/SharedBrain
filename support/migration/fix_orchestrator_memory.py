# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open("organs/D-Execution/organs/agent_orchestrator.py") as f:
    content = f.read()

imports = """
import logging
from typing import Dict, Any

try:
    from Z_Microkernel.organs.capability_registry import CapabilityRegistry, TaskRequest
    from Z_Microkernel.organs.bos_agent_router_bridge import agent_send
    from organs.D_Memory.organs.memory_gateway import global_memory_gateway
except ImportError:
    pass
"""
content = re.sub(
    r"import logging\nfrom typing import Dict, Any.*?from Z_Microkernel\.organs\.capability_registry import CapabilityRegistry, TaskRequest\n    from Z_Microkernel\.organs\.bos_agent_router_bridge import agent_send\nexcept ImportError:\n    pass\n",
    imports,
    content,
    flags=re.DOTALL,
)


replacement = """
                from engine.cli_avatar_worker import CliAvatarWorker

                # [Phase 2] D-Memory: Issue Cryptographic Token
                try:
                    from organs.D_Memory.organs.memory_gateway import global_memory_gateway
                    mem_uri, mem_token = global_memory_gateway.issue_access_pass(tool['id'], tool['role'])
                    env["BOS_MEMORY_URI"] = mem_uri
                    env["BOS_MEMORY_TOKEN"] = mem_token
                except Exception as e:
                    print(f"⚠️ [D-Memory] Failed to issue memory pass: {e}")

                worker = CliAvatarWorker(
"""

content = re.sub(
    r"                from engine\.cli_avatar_worker import CliAvatarWorker.*?                worker = CliAvatarWorker\(",
    replacement,
    content,
    flags=re.DOTALL,
)

with open("organs/D-Execution/organs/agent_orchestrator.py", "w") as f:
    f.write(content)
