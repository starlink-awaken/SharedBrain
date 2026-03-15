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

import os
import runpy
import sys


def main() -> None:
    print("⚠️  WARNING: 'bin/bos_cli.py' is deprecated and will be removed.")
    print("👉 Use 'bin/bos' or 'python3 -m bin.bos_cli.main' for the full-featured CLI.\n")

    # Bootstrap logic similar to the main CLI
    bos_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if bos_root not in sys.path:
        sys.path.insert(0, bos_root)

    # Redirect to the advanced CLI module
    try:
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
    except ImportError as exc:
        print(f"❌ Error redirecting to advanced CLI: {exc}")
        sys.exit(1)

if __name__ == "__main__":
    main()
