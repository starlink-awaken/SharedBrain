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

import sys
import runpy
import os

def main():
    print("⚠️  WARNING: 'bin/bos_cli.py' is deprecated and will be removed.")
    print("👉 Use 'bin/bos' or 'python3 -m bin.bos_cli.main' for the full-featured CLI.\n")
    
    # Bootstrap logic similar to the main CLI
    BOS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if BOS_ROOT not in sys.path:
        sys.path.insert(0, BOS_ROOT)
    
    # Redirect to the advanced CLI module
    try:
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
    except Exception as e:
        print(f"❌ Error redirecting to advanced CLI: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
