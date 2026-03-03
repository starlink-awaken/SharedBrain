# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py") as f:
    content = f.read()

# Completely rewrite the import injection block to be robust
content = content.replace(
    "try:\n            from workspace_manager import WorkspaceManager",
    'try:\n            import sys, os\n            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))\n            if project_root not in sys.path: sys.path.insert(0, project_root)\n            from organs.D_Execution.organs.workspace_manager import WorkspaceManager\n            from organs.D_Execution.organs.engine.context_injector import ContextInjector\n            from organs.D_Economy.organs.metabolism import MetabolicMonitor, StarvationError',
)

# And fix the previous bad replace
import re

content = re.sub(
    r"try:\n            from workspace_manager.*?from organs.D_Economy.organs.metabolism import MetabolicMonitor, StarvationError",
    'try:\n            import sys, os\n            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))\n            if project_root not in sys.path: sys.path.insert(0, project_root)\n            from organs.D_Execution.organs.workspace_manager import WorkspaceManager\n            from organs.D_Execution.organs.engine.context_injector import ContextInjector\n            from organs.D_Economy.organs.metabolism import MetabolicMonitor, StarvationError',
    content,
    flags=re.DOTALL,
)


with open("organs/D-Execution/organs/engine/cli_avatar_worker.py", "w") as f:
    f.write(content)
