#!/usr/bin/env python3
"""
Synapse v2 Proxy Script — 兼容层
将调用重定向到 Ring 2 系统服务层：08-infrastructure/02-systems/cortex/synapse.py
"""
import sys
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
TARGET_SCRIPT = ROOT_DIR / "08-infrastructure/02-systems/cortex/synapse.py"

if __name__ == "__main__":
    if not TARGET_SCRIPT.exists():
        print(f"Error: Target script not found at {TARGET_SCRIPT}")
        sys.exit(1)
    
    cmd = [sys.executable, str(TARGET_SCRIPT)] + sys.argv[1:]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        sys.exit(1)
