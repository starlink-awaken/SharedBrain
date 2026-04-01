# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.prompt_templates import (  # noqa: F401
    BUILTIN_TEMPLATES,
    PromptTemplate,
    PromptTemplateRegistry,
    TemplateRenderError,
    get_default_registry,
)

