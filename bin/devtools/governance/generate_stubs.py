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
# Generate Stubs ≡ Module
# 内涵 ≝ {Generate, Stubs}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, GenerateStubs)}
# 功能 ⊢ {Generate_Stubs, Init_Generate, Validate_Stubs}
# =============================================================================

import subprocess
from pathlib import Path


def generate_stubs():
    print("Generating type stubs for D-* symlink directories...")
    organs_dir = Path("organs")
    if not organs_dir.exists():
        print("organs/ not found.")
        return

    # Find all D_* symlinks or directories
    for p in organs_dir.iterdir():
        if p.name.startswith("D_") and p.is_dir():
            print(f"Generating stubs for {p.name}...")
            # Use stubgen to generate .pyi files
            subprocess.run(
                [
                    "./.venv/bin/python3",
                    "./.venv/bin/stubgen",
                    "-p",
                    f"organs.{p.name}",
                    "-o",
                    ".",  # Output into current directory so organs/D_xxx gets populated
                    "--ignore-errors",
                ]
            )

    # Also for nucleus/Z_*
    nucleus_dir = Path("nucleus")
    if nucleus_dir.exists():
        for p in nucleus_dir.iterdir():
            if p.name.startswith("Z_") and p.is_dir():
                print(f"Generating stubs for {p.name}...")
                subprocess.run(
                    [
                        "./.venv/bin/python3",
                        "./.venv/bin/stubgen",
                        "-p",
                        f"nucleus.{p.name}",
                        "-o",
                        ".",
                        "--ignore-errors",
                    ]
                )


if __name__ == "__main__":
    generate_stubs()
