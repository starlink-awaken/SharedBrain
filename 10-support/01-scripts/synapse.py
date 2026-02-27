#!/usr/bin/env python3
"""
Synapse v2 Proxy Script — 兼容层
When run as CLI: delegates to 08-infrastructure/02-systems/cortex/synapse.py via subprocess.
When imported as module: re-exports the real API from cortex/synapse.py.
"""
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
TARGET_SCRIPT = ROOT_DIR / "08-infrastructure/02-systems/cortex/synapse.py"

# When imported as a module (not run as CLI), expose the real cortex synapse API.
if __name__ != "__main__":
    _cortex_path = str(ROOT_DIR / "08-infrastructure/02-systems/cortex")
    if _cortex_path not in sys.path:
        sys.path.insert(0, _cortex_path)
    # Import and re-export everything from the real synapse
    from synapse import *  # noqa: F401, F403
    from synapse import __all__  # noqa: F401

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
