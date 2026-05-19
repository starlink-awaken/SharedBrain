from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Check Import Layer Isolation ≡ Module
# 内涵 ≝ {Check, Import, Layer, Isolation}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CheckImportLayerIsolation)}
# 功能 ⊢ {Check_Import, Import_Layer, Layer_Init}
# =============================================================================

"""Check import layer isolation violations.

Enforces that Z-Spore, Z-Microkernel, and organs layers do not directly
import from nucleus.interfaces. They must use the facade modules instead.
"""

import subprocess
import sys


def check_violations(search_path: str) -> list[str]:
    """Check for direct imports from nucleus.interfaces in the given path.

    Excludes facade/interfaces subdirectories and init/ directories, which are
    sanctioned re-export bridges that legitimately wrap nucleus.interfaces.
    """
    result = subprocess.run(
        [
            "rg",
            r"from nucleus\.interfaces import",
            "--files-with-matches",
            search_path,
            "--glob",
            "*.py",
            "--glob",
            "*.pyi",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode not in (0, 1):
        print("ERROR: ripgrep not found. Install with: pip install ripgrep")
        sys.exit(1)
    raw = [f for f in result.stdout.strip().split("\n") if f]
    # Filter out facade/interfaces/init subdirectories (sanctioned re-export bridges)
    return [
        f
        for f in raw
        if "/interfaces/" not in f and "/init/" not in f and "/facade" not in f
    ]


def main() -> None:
    layers = [
        ("Z-Spore", "nucleus/Z-Spore/"),
        ("Z-Microkernel", "nucleus/Z-Microkernel/"),
        ("organs", "organs/"),
    ]

    all_violations: dict[str, list[str]] = {}
    for name, path in layers:
        violations = check_violations(path)
        if violations:
            all_violations[name] = violations

    if all_violations:
        print("=" * 60)
        print("LAYER ISOLATION VIOLATIONS DETECTED")
        print("=" * 60)
        for layer_name, files in all_violations.items():
            print(f"\n{layer_name} layer:")
            for f in files:
                print(f"  - {f}")
        print()
        print("All modules must use facade interfaces instead of")
        print("directly importing from nucleus.interfaces.")
        print("=" * 60)
        sys.exit(1)

    print("Layer isolation checks passed.")


if __name__ == "__main__":
    main()
