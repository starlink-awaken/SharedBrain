from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#  Plugin Runner ≡ Module
# 内涵 ≝ {, Plugin, Runner}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PluginRunner)}
# 功能 ⊢ {Plugin_Runner, Init_Plugin, Validate_Runner}
# =============================================================================

"""
---
Type: Internal
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: nucleus/interfaces
Summary: Plugin subprocess runner — entry point spawned by PluginSandbox for isolated execute() calls.
Tags:
  - plugin
  - runner
  - subprocess
  - m5
Authority: nucleus/Z-Core/L2-Law/plugin-spec.md
---

Usage (internal — do not invoke directly):
    python3 -m nucleus.Z_Spore.interfaces._plugin_runner <plugin_name> <task_file>

Stdout: JSON result dict  { success, output, error, eu_consumed }
Exit code: 0 always (errors are encoded in the result dict).
"""


import asyncio
import json
import sqlite3
import sys
from pathlib import Path


async def main(plugin_name: str, task_file: str) -> None:
    """Load plugin, execute task, print JSON result to stdout."""
    result: dict

    # --- Load task from file ---
    try:
        task_path = Path(task_file)
        task: dict = json.loads(task_path.read_text())
    except (json.JSONDecodeError, ValueError) as exc:
        _print_error(f"failed to read task file {task_file!r}: {exc}")
        return

    # --- Load plugin via PluginLoader ---
    try:
        from .plugin_loader import PluginLoader

        loader = PluginLoader()
        plugin = loader.load(plugin_name)
    except ImportError as exc:
        _print_error(f"ImportError: {exc}")
        return
    except FileNotFoundError as exc:
        _print_error(f"plugin not found: {exc}")
        return

    # --- Init plugin ---
    try:
        await plugin.init({})
    except Exception as exc:  # noqa: BLE001 — plugin sandbox: init() is user-defined; cannot predict exception types
        _print_error(f"init() raised {type(exc).__name__}: {exc}")
        return

    # --- Execute task ---
    try:
        result = await plugin.execute(task)
    except sqlite3.Error as exc:
        _print_error(f"execute() raised {type(exc).__name__}: {exc}")
        return
    except Exception as exc:  # noqa: BLE001 — plugin sandbox: execute() is user-defined; cannot predict exception types
        _print_error(f"execute() raised {type(exc).__name__}: {exc}")
        return

    # --- Emit result ---
    try:
        print(json.dumps(result))
    except (TypeError, ValueError) as exc:
        _print_error(f"result not JSON-serializable: {exc}")


def _print_error(error: str) -> None:
    """Print a canonical failure result dict to stdout."""
    print(
        json.dumps(
            {
                "success": False,
                "output": None,
                "error": error,
                "eu_consumed": 0.0,
            }
        )
    )


if __name__ == "__main__":
    if len(sys.argv) < 3:  # noqa: PLR2004
        _print_error("usage: _plugin_runner <plugin_name> <task_file>")
        sys.exit(0)

    asyncio.run(main(sys.argv[1], sys.argv[2]))
