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
# Bos Daemon ≡ Daemon
# 内涵 ≝ {Bos, Daemon}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosDaemon)}
# 功能 ⊢ {Bos_Daemon, Init_Bos, Validate_Daemon}
# =============================================================================

# ---
# Type: Tool
# Layer: L0
# Domain: CLI
# Status: DEPRECATED
# Version: 2.2.0
# Owner: "@Builder"
# Summary: Legacy daemon shim. Redirects to the canonical daemon command.
# ---
"""B-OS Daemon Shim (DEPRECATED).

Redirects to 'bin/bos daemon' for process lifecycle management.

Usage:
    bos_daemon.py start
    bos_daemon.py stop
    bos_daemon.py status

Note: This script is deprecated. Use 'bin/bos daemon' instead.
"""


import importlib.util
import runpy
import sys
from collections.abc import Callable
from pathlib import Path


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load bootstrap helper."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_daemon").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_daemon_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    _load_bootstrap_helper()()

from bin.bos_tool import BOSCLI, exit_codes  # noqa: E402

_PACKAGE_DIR = Path(__file__).resolve().with_name("bos_daemon")
if _PACKAGE_DIR.is_dir():
    __path__ = [str(_PACKAGE_DIR)]


def main() -> int:
    """Main entry point."""
    cli = BOSCLI(
        name="bos_daemon",
        description="B-OS Daemon Shim (DEPRECATED - Use 'bin/bos daemon' instead)",
        version="2.2.0",
    )

    cli.add_argument("command", nargs="?", help="Daemon command (start, stop, status)")
    cli.add_argument("args", nargs="*", help="Additional arguments")

    args = cli.parse_args()

    cli.warning("'bin/bos_daemon.py' is deprecated and will be removed.")
    cli.info("👉 Use 'bin/bos daemon' for process lifecycle management.\n")

    try:
        ensure_project_root_on_sys_path = _load_bootstrap_helper()
        ensure_project_root_on_sys_path()
        sys.argv = [sys.argv[0], "daemon", *(args.command or []), *(args.args or [])]
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
        return exit_codes.OK
    except ImportError as exc:
        cli.error(f"Error redirecting to advanced CLI: {exc}")
        return exit_codes.ERROR


if __name__ == "__main__":
    sys.exit(main())
