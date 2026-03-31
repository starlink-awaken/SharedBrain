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
