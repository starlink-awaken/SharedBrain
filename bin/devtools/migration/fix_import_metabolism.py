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

# Fix the import path for metabolism
content = content.replace(
    "from D_Economy.organs.metabolism import", "from organs.D_Economy.organs.metabolism import"
)

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py", "w") as f:
    f.write(content)
