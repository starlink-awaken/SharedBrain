from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
Command registry for BOS CLI.

Provides automatic command discovery and registration.
"""


from collections.abc import Callable

# Re-export from submodules
from .base import Command, ParserCommand, SimpleCommand
from .registry import CommandRegistry, get_registry, register, register_handler
from .wrapper import AdapterCommand, adapt_module

# Legacy API for backward compatibility
_COMMAND_REGISTRY: dict[str, type[Command]] = {}
_COMMAND_HANDLERS: dict[str, Callable] = {}


class BaseCommand(Command):
    """Alias for Command - kept for backward compatibility."""

    pass


def register_command(name: str, handler: Callable) -> None:
    """Register a command handler function."""
    _COMMAND_HANDLERS[name] = handler


def get_command(name: str) -> type[Command] | None:
    """Get command class by name."""
    return _COMMAND_REGISTRY.get(name)


def get_handler(name: str) -> Callable | None:
    """Get command handler by name."""
    return _COMMAND_HANDLERS.get(name)


def list_commands() -> list[str]:
    """List all registered commands."""
    return list(_COMMAND_REGISTRY.keys())


def discover_commands() -> dict[str, type[Command]]:
    """Discover and load all commands (legacy)."""
    global _COMMAND_REGISTRY
    if _COMMAND_REGISTRY:
        return _COMMAND_REGISTRY
    # Lazy import - commands registered via import side effects
    return _COMMAND_REGISTRY


__all__ = [
    "BaseCommand",
    "Command",
    "SimpleCommand",
    "ParserCommand",
    "AdapterCommand",
    "CommandRegistry",
    "register_command",
    "get_command",
    "get_handler",
    "list_commands",
    "discover_commands",
    "adapt_module",
    "get_registry",
    "register",
    "register_handler",
]
