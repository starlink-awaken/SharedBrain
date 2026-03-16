#!/usr/bin/env python3
"""
---
Type: Tool
Status: DEPRECATED
Version: 2.0.0
Owner: "@Builder"
Summary: Legacy daemon shim. DEPRECATED: Use 'bin/bos daemon' instead.
---
"""
import os
import sys
from pathlib import Path

def main():
    print("⚠️  WARNING: 'bin/bos_daemon.py' is deprecated and will be removed.")
    print("👉 Use 'bin/bos daemon' for process lifecycle management.\n")
    
    script_path = Path(__file__).resolve()
    repo_root = script_path.parent.parent
    bos_bin = repo_root / "bin" / "bos"
    
    # Forward all arguments to 'bin/bos daemon'
    cmd = [sys.executable, str(bos_bin), "daemon"] + sys.argv[1:]
    os.execv(sys.executable, [sys.executable] + cmd)

if __name__ == "__main__":
    main()
