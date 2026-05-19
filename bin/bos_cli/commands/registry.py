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
# Registry ≡ Module
# 内涵 ≝ {Registry}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Registry)}
# 功能 ⊢ {Init_Registry, Execute_Registry, Validate_Registry}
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
Command registry for BOS CLI - manages command registration and dispatch.
"""


import argparse
import sys
from collections.abc import Callable

from .base import Command


class CommandRegistry:
    """Registry for BOS CLI commands.

    Manages command registration, discovery, and dispatch.
    """

    def __init__(self) -> None:
        self._commands: dict[str, Command] = {}
        self._parsers: dict[str, argparse.ArgumentParser] = {}
        self._handlers: dict[str, Callable] = {}

    def register_command(self, command: Command) -> None:
        """Register a command.

        Args:
            command: Command instance to register.
        """
        self._commands[command.name] = command

    def register_handler(self, name: str, handler: Callable) -> None:
        """Register a command handler function.

        Args:
            name: Command name.
            handler: Handler function.
        """
        self._handlers[name] = handler

    def register_parser(self, name: str, parser: argparse.ArgumentParser) -> None:
        """Register a pre-built argument parser.

        Args:
            name: Command name.
            parser: Argument parser.
        """
        self._parsers[name] = parser

    def get_command(self, name: str) -> Command | None:
        """Get command by name."""
        return self._commands.get(name)

    def get_handler(self, name: str) -> Callable | None:
        """Get handler by name."""
        return self._handlers.get(name)

    def list_commands(self) -> list[str]:
        """List all registered commands."""
        return list(self._commands.keys())

    def build_parser(self, prog: str = "bos") -> argparse.ArgumentParser:
        """Build the main argument parser with all registered commands.

        Args:
            prog: Program name.

        Returns:
            Configured ArgumentParser.
        """
        parser = argparse.ArgumentParser(
            prog=prog,
            description="SharedBrain B-OS CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        subparsers = parser.add_subparsers(dest="command", metavar="<command>")

        # Register all commands
        for name, command in self._commands.items():
            cmd_parser = subparsers.add_parser(
                name,
                help=command.help,
                description=command.description,
                formatter_class=argparse.RawDescriptionHelpFormatter,
            )
            command.register(cmd_parser)
            self._parsers[name] = cmd_parser

        # Also register handlers
        for name, _handler in self._handlers.items():
            if name not in self._parsers:
                cmd_parser = subparsers.add_parser(name)
                self._parsers[name] = cmd_parser

        return parser

    def dispatch(self, args: argparse.Namespace) -> None:
        """Dispatch to the appropriate command handler.

        Args:
            args: Parsed arguments.
        """
        command = getattr(args, "command", None)
        if not command:
            print("Error: No command specified. Use --help for usage information.")
            sys.exit(1)

        # Try command object first
        cmd = self.get_command(command)
        if cmd:
            cmd.handle(args)
            return

        # Try handler function
        handler = self.get_handler(command)
        if handler:
            handler(args)
            return

        print(f"Error: Unknown command '{command}'")
        sys.exit(1)


# Global registry instance
_global_registry: CommandRegistry | None = None


def get_registry() -> CommandRegistry:
    """Get the global command registry."""
    global _global_registry
    if _global_registry is None:
        _global_registry = CommandRegistry()
    return _global_registry


def register(command: Command) -> None:
    """Register a command with the global registry."""
    get_registry().register_command(command)


def register_handler(name: str, handler: Callable) -> None:
    """Register a handler function with the global registry."""
    get_registry().register_handler(name, handler)


__all__ = [
    "CommandRegistry",
    "Command",
    "get_registry",
    "register",
    "register_handler",
]
