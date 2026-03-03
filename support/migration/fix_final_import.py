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

content = content.replace(
    "from nucleus.Z_Microkernel.organs.bos_agent_router_bridge",
    "from Z_Microkernel.organs.bos_agent_router_bridge",
)
content = content.replace(
    "from nucleus.Z_Microkernel.organs.capability_registry",
    "from Z_Microkernel.organs.capability_registry",
)

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py", "w") as f:
    f.write(content)
