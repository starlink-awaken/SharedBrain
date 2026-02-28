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
    _self_dir = str(Path(__file__).parent)
    if _cortex_path not in sys.path:
        sys.path.insert(0, _cortex_path)
    # Temporarily remove this proxy's directory and clear the partial module entry
    # from sys.modules to avoid circular import when re-importing the real synapse.
    _removed = _self_dir in sys.path
    if _removed:
        sys.path.remove(_self_dir)
    # Remove partially-initialized self from sys.modules so the real synapse can load
    sys.modules.pop("synapse", None)
    try:
        # Import and re-export everything from the real synapse
        from synapse import *  # noqa: F401, F403
        from synapse import __all__  # noqa: F401
    finally:
        if _removed:
            sys.path.insert(0, _self_dir)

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
