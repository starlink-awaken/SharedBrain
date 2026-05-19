"""
---
Type: Organ
Layer: L3
Domain: D-Intelligence
Subdomain: smart_assistant/handlers
Status: ACTIVE
Summary: Command handlers for Smart Assistant
Authority: D-Intelligence/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from .system_handlers import (
    handle_action,
    handle_config,
    handle_help,
    handle_query,
    handle_status,
)

__all__ = [
    "handle_query",
    "handle_action",
    "handle_help",
    "handle_status",
    "handle_config",
]
