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
# Wrapper ≡ Module
# 内涵 ≝ {Wrapper}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Wrapper)}
# 功能 ⊢ {Init_Wrapper, Execute_Wrapper, Validate_Wrapper}
# =============================================================================

# ---
# domain: bin
# layer: cli
# status: active
# ---
# Type: Module
# Status: ACTIVE
# Layer: L4
# Domain: CLI
"""
Command adapter - wraps existing command modules for use with the new registry.
"""


import argparse
import importlib
from collections.abc import Callable
from typing import Any

from bin.bos_cli.commands.base import Command


class AdapterCommand(Command):
    """Adapter for existing command modules.

    Wraps existing handle_X and register_X_parser functions
    into the new Command interface.
    """

    def __init__(
        self,
        name: str,
        help: str,
        description: str = "",
        register_func: Callable[[Any], None] | None = None,
        handler: Callable[[Any], None] | None = None,
    ) -> None:
        self.name = name
        self.help = help
        self.description = description
        self._register_func = register_func
        self._handler = handler

    def register(self, parser: argparse.ArgumentParser) -> None:
        """Register command arguments.

        If a register function was provided, use it.
        Otherwise, add a simple help argument.
        """
        if self._register_func:
            self._register_func(parser)
        else:
            # No arguments needed
            pass

    def handle(self, args: argparse.Namespace) -> None:
        """Execute the command handler."""
        if self._handler:
            self._handler(args)


def adapt_module(
    module_name: str,
    name: str,
    help_text: str,
    description: str = "",
) -> AdapterCommand:
    """Adapt an existing command module to the new interface.

    Args:
        module_name: Name of the module (e.g., "ask" for bin.bos_cli.ask)
        name: Command name
        help_text: Help text
        description: Description

    Returns:
        AdapterCommand instance
    """
    try:
        module = importlib.import_module(f"bin.bos_cli.{module_name}")

        # Get handler and register function
        handler = getattr(module, f"handle_{module_name}", None)
        register_func = getattr(module, f"register_{module_name}_parser", None)

        return AdapterCommand(
            name=name,
            help=help_text,
            description=description,
            register_func=register_func,
            handler=handler,
        )
    except ImportError as e:
        print(f"Warning: Could not import {module_name}: {e}")
        return AdapterCommand(name=name, help=help_text)


__all__ = ["AdapterCommand", "adapt_module"]
