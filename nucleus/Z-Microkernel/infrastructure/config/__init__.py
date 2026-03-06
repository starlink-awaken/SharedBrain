"""
---
Type: Module
Status: Production
Layer: Z-Microkernel
Summary: Configuration infrastructure
---

Configuration infrastructure for loading and resolving settings.
"""

from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

# EnvResolver is in D-Execution
try:
    from organs.D_Execution.organs.engine.env_resolver import EnvResolver
except ImportError:
    EnvResolver = None

__all__ = [
    "ConfigLoader",
    "EnvResolver",
]
