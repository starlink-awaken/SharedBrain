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
# Base ≡ Module
# 内涵 ≝ {Base}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Base)}
# 功能 ⊢ {Init_Base, Execute_Base, Validate_Base}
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
Base command interface for BOS CLI commands.
"""


import argparse
from abc import ABC, abstractmethod
from collections.abc import Callable


class Command(ABC):
    """Abstract base class for BOS CLI commands.

    All commands should inherit from this class and implement
    the register() and handle() methods.

    Example:
        class HelloCommand(Command):
            name = "hello"
            help = "Say hello"

            def register(self, parser):
                parser.add_argument("name", help="Name to greet")

            def handle(self, args):
                print(f"Hello, {args.name}!")
    """

    name: str = ""
    help: str = ""
    description: str = ""

    @abstractmethod
    def register(self, parser: argparse.ArgumentParser) -> None:
        """Register command arguments and subcommands.

        Args:
            parser: The argument parser for this command.
        """
        pass

    @abstractmethod
    def handle(self, args: argparse.Namespace) -> None:
        """Handle command execution.

        Args:
            args: Parsed command-line arguments.
        """
        pass


class SimpleCommand(Command):
    """Command with a simple handler function.

    Use this for commands that don't need complex subcommands.
    """

    def __init__(
        self, name: str, help: str, handler: Callable[[argparse.Namespace], None]
    ) -> None:
        self.name = name
        self.help = help
        self._handler = handler

    def register(self, parser: argparse.ArgumentParser) -> None:
        # No additional arguments needed
        pass

    def handle(self, args: argparse.Namespace) -> None:
        self._handler(args)


class ParserCommand(Command):
    """Command that uses a custom register function.

    Use this to wrap existing parser registration functions.
    """

    def __init__(
        self,
        name: str,
        help: str,
        register_func: Callable[[argparse.ArgumentParser], None],
        handler: Callable[[argparse.Namespace], None],
    ) -> None:
        self.name = name
        self.help = help
        self._register_func = register_func
        self._handler = handler

    def register(self, parser: argparse.ArgumentParser) -> None:
        self._register_func(parser)

    def handle(self, args: argparse.Namespace) -> None:
        self._handler(args)


__all__ = ["Command", "SimpleCommand", "ParserCommand"]
