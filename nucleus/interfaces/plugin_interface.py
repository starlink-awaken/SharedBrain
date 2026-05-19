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
# Plugin Interface ≡ Module
# 内涵 ≝ {Plugin, Interface}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PluginInterface)}
# 功能 ⊢ {Plugin_Interface, Init_Plugin, Validate_Interface}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.plugin_interface import (  # noqa: F401
    PluginMetadata,
    SynapsePlugin,
)

