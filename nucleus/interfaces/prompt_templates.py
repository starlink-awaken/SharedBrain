# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.prompt_templates import (  # noqa: F401
    PromptTemplate,
    TemplateRenderError,
    PromptTemplateRegistry,
    BUILTIN_TEMPLATES,
    get_default_registry,
)

