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
