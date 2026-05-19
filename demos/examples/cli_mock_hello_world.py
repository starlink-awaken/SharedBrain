from __future__ import annotations
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli Mock Hello World ≡ CLI
# 内涵 ≝ {Cli, Mock, Hello, World}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, CliMockHelloWorld)}
# 功能 ⊢ {Cli_Mock, Mock_Hello, Hello_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: demo
# status: active
# ---

import runpy
from pathlib import Path

if __name__ == "__main__":
    demo_path = Path(__file__).resolve().parent / "demos" / "cli_mock_hello_world.py"
    runpy.run_path(str(demo_path), run_name="__main__")
