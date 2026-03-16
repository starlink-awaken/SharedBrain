#!/usr/bin/env python3
# ---
# domain: bin
# layer: cli
# status: DEPRECATED
# ---
"""
B-OS CLI — Legacy shim.
DEPRECATED: Use 'bin/bos' or 'python3 -m bin.bos_cli.main' instead.
"""
from __future__ import annotations

import importlib.util
import runpy
import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    _bootstrap_path = Path(__file__).resolve().parent / "bos_cli" / "bootstrap.py"
    _bootstrap_spec = importlib.util.spec_from_file_location("bin_bos_cli_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None and _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from bin.bos_cli.bootstrap import ensure_project_root_on_sys_path


def main() -> None:
    print("⚠️  WARNING: 'bin/bos_cli.py' is deprecated and will be removed.")
    print("👉 Use 'bin/bos' or 'python3 -m bin.bos_cli.main' for the full-featured CLI.\n")

    ensure_project_root_on_sys_path()

    # Redirect to the advanced CLI module
    try:
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
    except ImportError as exc:
        print(f"❌ Error redirecting to advanced CLI: {exc}")
        sys.exit(1)

if __name__ == "__main__":
    main()
