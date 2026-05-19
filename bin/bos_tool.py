from __future__ import annotations

#!/usr/bin/env python3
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
# Bos Tool ≡ Tool
# 内涵 ≝ {Bos, Tool}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosTool)}
# 功能 ⊢ {Bos_Tool, Init_Bos, Validate_Tool}
# =============================================================================

# ---
# Type: Tool
# Layer: L0
# Domain: CLI
# Status: ACTIVE
# Version: 1.0.0
# Owner: '@Prime'
# Summary: 'Unified CLI framework for B-OS tools.'
# ---
"""B-OS Unified CLI Framework.

Provides standardized CLI infrastructure for all B-OS tools:
- Consistent argument parsing
- Standardized exit codes
- Unified logging setup
- Common validation utilities

Usage:
    from bin.bos_tool import BOSCLI, exit_codes

    cli = BOSCLI(name="my_tool", description="My tool description")
    cli.add_argument("--foo", help="Foo option")
    args = cli.parse_args()

    # Your logic here
    cli.info("Processing...")

    return exit_codes.OK
"""


import argparse
import importlib.util
import logging
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load the shared CLI bootstrap helper for direct script execution."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    _load_bootstrap_helper()()

from nucleus.Z_Microkernel.constants import LoggingConfig  # noqa: E402


class ExitCodes:
    """Standard exit codes following POSIX conventions."""
    OK = 0
    ERROR = 1
    USAGE = 2
    CONFIG_ERROR = 3
    PERMISSION_DENIED = 4
    NOT_FOUND = 5
    TIMEOUT = 124
    INTERRUPTED = 130


exit_codes = ExitCodes()


class BOSCLI:
    """Unified CLI framework for B-OS tools.

    Provides standardized CLI infrastructure with consistent
    argument parsing, logging, and exit code handling.
    """

    def __init__(
        self,
        name: str,
        description: str,
        version: str = "1.0.0",
        epilog: str | None = None,
    ) -> None:
        """Initialize CLI framework.

        Args:
            name: Tool name
            description: Tool description
            version: Tool version
            epilog: Additional help text
        """
        self.name = name
        self.version = version
        self.logger = LoggingConfig.setup_logging(f"bos.{name}")

        self.parser = argparse.ArgumentParser(
            prog=name,
            description=description,
            epilog=epilog,
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )

        # Add standard arguments
        self.parser.add_argument(
            "--version",
            action="version",
            version=f"%(prog)s {version}",
        )
        self.parser.add_argument(
            "--verbose", "-v",
            action="store_true",
            help="Enable verbose output (DEBUG level)",
        )
        self.parser.add_argument(
            "--quiet", "-q",
            action="store_true",
            help="Suppress non-error output",
        )

        self.args: argparse.Namespace | None = None

    def add_argument(self, *args: Any, **kwargs: Any) -> None:
        """Add argument to parser."""
        self.parser.add_argument(*args, **kwargs)

    def add_subcommand(
        self,
        name: str,
        help: str,
        handler: Callable[[argparse.Namespace], int],
    ) -> argparse.ArgumentParser:
        """Add subcommand.

        Args:
            name: Subcommand name
            help: Subcommand help text
            handler: Function to handle subcommand

        Returns:
            Subparser for additional arguments
        """
        if not hasattr(self, 'subparsers'):
            self.subparsers = self.parser.add_subparsers(dest='command')

        subparser = self.subparsers.add_parser(name, help=help)
        subparser.set_defaults(handler=handler)
        return subparser

    def parse_args(self) -> argparse.Namespace:
        """Parse command line arguments."""
        self.args = self.parser.parse_args()

        # Adjust log level based on verbosity
        if self.args.verbose:
            self.logger.setLevel(logging.DEBUG)
        elif self.args.quiet:
            self.logger.setLevel(logging.ERROR)

        return self.args

    def info(self, message: str) -> None:
        """Log info message (if not quiet)."""
        self.logger.info(message)
        if not self.args or not self.args.quiet:
            print(message)

    def error(self, message: str) -> None:
        """Log error message."""
        self.logger.error(message)
        print(f"ERROR: {message}", file=sys.stderr)

    def warning(self, message: str) -> None:
        """Log warning message (if not quiet)."""
        self.logger.warning(message)
        if not self.args or not self.args.quiet:
            print(f"WARNING: {message}")

    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)

    def run(self, handler: Callable[[argparse.Namespace], int]) -> int:
        """Run CLI with handler.

        Args:
            handler: Function to handle command

        Returns:
            Exit code
        """
        try:
            args = self.parse_args()

            # Check for subcommand handler
            if hasattr(args, 'handler'):
                return args.handler(args)

            return handler(args)

        except KeyboardInterrupt:
            self.warning("\nInterrupted by user")
            return exit_codes.INTERRUPTED

        except Exception as e:
            self.error(f"Unexpected error: {e}")
            self.logger.exception("Full traceback:")
            return exit_codes.ERROR


def validate_environment(requirements: list[str]) -> tuple[bool, list[str]]:
    """Validate environment requirements.

    Args:
        requirements: List of required environment variables

    Returns:
        Tuple of (is_valid, missing_vars)
    """
    import os

    missing = []
    for var in requirements:
        if not os.environ.get(var):
            missing.append(var)

    return len(missing) == 0, missing


def confirm_action(prompt: str, default: bool = False) -> bool:
    """Confirm action with user.

    Args:
        prompt: Confirmation prompt
        default: Default answer (True/False)

    Returns:
        User confirmation
    """
    suffix = " [Y/n] " if default else " [y/N] "
    response = input(prompt + suffix).strip().lower()

    if not response:
        return default

    return response in ('y', 'yes')


def print_table(
    headers: list[str],
    rows: list[list[str]],
    max_width: int = 80,
) -> None:
    """Print formatted table.

    Args:
        headers: Column headers
        rows: Table rows
        max_width: Maximum table width
    """
    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # Print headers
    header_line = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths, strict=False))
    print(header_line)
    print("-" * len(header_line))

    # Print rows
    for row in rows:
        row_line = " | ".join(
            str(cell).ljust(w) for cell, w in zip(row, col_widths, strict=False)
        )
        print(row_line)


# Re-export
__all__ = [
    "BOSCLI",
    "ExitCodes",
    "exit_codes",
    "confirm_action",
    "print_table",
    "validate_environment",
]
