from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: Legacy BOS CLI shim. Redirects to `bin.bos_cli.main` with a warning.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Cli ≡ CLI
# 内涵 ≝ {Bos, Cli}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosCli)}
# 功能 ⊢ {Bos_Cli, Init_Bos, Validate_Cli}
# =============================================================================



import importlib.util
import runpy
from collections.abc import Callable
from pathlib import Path


def _load_bootstrap_helper() -> Callable[[], None]:
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


def main() -> None:
    print("⚠️  WARNING: 'bin/bos_cli.py' is deprecated and redirects to 'bin/bos'.")
    print("👉 Use 'bin/bos' for the canonical CLI entry point.\n")
    try:
        ensure_project_root_on_sys_path = _load_bootstrap_helper()
        ensure_project_root_on_sys_path()
        runpy.run_module("bin.bos_cli.main", run_name="__main__", alter_sys=True)
    except ImportError as exc:
        print(f"❌ Error redirecting to advanced CLI: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
