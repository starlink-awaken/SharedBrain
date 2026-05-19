"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Plugin Sandbox ≡ Module
# 内涵 ≝ {Plugin, Sandbox}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PluginSandbox)}
# 功能 ⊢ {Plugin_Sandbox, Init_Plugin, Validate_Sandbox}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.plugin_sandbox import (  # noqa: F401
    PluginSandbox,
    SandboxConfig,
    _set_memory_limit,
)
