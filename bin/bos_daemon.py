#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 2.1.0
Owner: "@Builder"
Summary: Legacy daemon shim. Redirects to the canonical daemon command while preserving canonical imports.
---
"""

from __future__ import annotations

from collections.abc import Callable
import importlib.util
import runpy
import sys
from pathlib import Path

from organs.D_Gateway.organs.mcp_server import MCPServerManager  # noqa: F401

_PACKAGE_DIR = Path(__file__).resolve().with_name("bos_daemon")
if _PACKAGE_DIR.is_dir():
    __path__ = [str(_PACKAGE_DIR)]


def _load_bootstrap_helper() -> Callable[[], None]:
    bootstrap_path = Path(__file__).resolve().with_name("bos_daemon").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_daemon_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


def main() -> None:
    print("⚠️  WARNING: 'bin/bos_daemon.py' is deprecated and will be removed.")
    print("👉 Use 'bin/bos daemon' for process lifecycle management.\n")
    try:
        ensure_project_root_on_sys_path = _load_bootstrap_helper()
        ensure_project_root_on_sys_path()
        sys.argv = [sys.argv[0], "daemon", *sys.argv[1:]]
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
    except ImportError as exc:
        print(f"❌ Error redirecting to advanced CLI: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
