# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py") as f:
    content = f.read()

# Instead of complex dynamic imports in the middle of a function, put them at the top
top_imports = """
import os
import subprocess
import threading
import time
import logging

import sys
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Standard imports
from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import agent_send, agent_receive, agent_ack
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry, AgentCard
from organs.D_Execution.organs.workspace_manager import WorkspaceManager
from organs.D_Execution.organs.engine.context_injector import ContextInjector
from organs.D_Economy.organs.metabolism import MetabolicMonitor, StarvationError

logger = logging.getLogger("bos_daemon.cli_avatar_worker")
"""

content = re.sub(
    r'import os.*?logger = logging\.getLogger\("bos_daemon\.cli_avatar_worker"\)',
    top_imports,
    content,
    flags=re.DOTALL,
)

# Remove the try/except import block inside _execute_cli_task
content = re.sub(
    r"        try:\n            import sys, os.*?from organs\.D_Economy\.organs\.metabolism import MetabolicMonitor, StarvationError\n        except ImportError:.*?\n",
    "",
    content,
    flags=re.DOTALL,
)


with open("organs/D-Execution/organs/engine/cli_avatar_worker.py", "w") as f:
    f.write(content)
