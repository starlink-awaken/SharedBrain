# ---
# domain: D-Execution
# layer: demo
# status: active
# ---
from __future__ import annotations

import runpy
from pathlib import Path

if __name__ == "__main__":
    demo_path = Path(__file__).resolve().parent / "demos" / "cli_mock_hello_world.py"
    runpy.run_path(str(demo_path), run_name="__main__")
