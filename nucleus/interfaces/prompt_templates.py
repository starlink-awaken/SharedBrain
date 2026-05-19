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
# Prompt Templates ≡ Module
# 内涵 ≝ {Prompt, Templates}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PromptTemplates)}
# 功能 ⊢ {Prompt_Templates, Init_Prompt, Validate_Templates}
# =============================================================================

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

