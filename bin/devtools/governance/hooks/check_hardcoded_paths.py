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
# Check Hardcoded Paths ≡ Module
# 内涵 ≝ {Check, Hardcoded, Paths}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CheckHardcodedPaths)}
# 功能 ⊢ {Check_Hardcoded, Hardcoded_Paths, Paths_Init}
# =============================================================================

"""
Pre-commit hook: Check for hardcoded database paths
"""
import re
import sys
from pathlib import Path

import click

# Patterns that indicate hardcoded paths
HARDCODED_PATTERNS = [
    r'["\']organs/D-\w+/data/[^"\']+\.db["\']',
    r'["\']nucleus/Z-Microkernel/data/[^"\']+\.db["\']',
    r'["\']05-Memory/[^"\']+["\']',
    r'["\']06-Excrete/[^"\']+["\']',
    r'["\']Z-Microkernel/data/[^"\']+["\']',
    r'["\']\.crush/crush\.db["\']',
]


def check_file(file_path: Path) -> list:
    """Check a Python file for hardcoded paths."""
    violations = []

    try:
        content = file_path.read_text(encoding="utf-8")
        lines = content.split("\n")

        for line_num, line in enumerate(lines, 1):
            # Skip comments
            if line.strip().startswith("#"):
                continue

            # Skip if already using proper resolvers
            if "ProjectPaths" in line or "PathResolver" in line:
                continue

            # Check for hardcoded patterns
            for pattern in HARDCODED_PATTERNS:
                if re.search(pattern, line):
                    violations.append(
                        {
                            "line": line_num,
                            "content": line.strip(),
                        }
                    )
                    break

    except re.error as e:
        click.echo(f"⚠️  Warning: Could not read {file_path}: {e}")

    return violations


def main():
    """Main check function."""
    if len(sys.argv) < 2:
        sys.exit(0)

    all_violations = {}

    for file_path_str in sys.argv[1:]:
        file_path = Path(file_path_str)

        if not file_path.exists() or not file_path.suffix == ".py":
            continue

        violations = check_file(file_path)
        if violations:
            all_violations[file_path] = violations

    if all_violations:
        click.echo("❌ ERROR: Hardcoded database paths found!")
        click.echo("")
        click.echo("Please use ProjectPaths instead of hardcoded paths:")
        click.echo("")

        for file_path, violations in all_violations.items():
            click.echo(f"  {file_path}:")
            for v in violations[:3]:  # Show first 3
                click.echo(f"    Line {v['line']}: {v['content'][:80]}")
            if len(violations) > 3:
                click.echo(f"    ... and {len(violations) - 3} more")
            click.echo("")

        click.echo("Example fix:")
        click.echo('  OLD: db_path = "organs/D-Economy/data/ACT-metabolic.db"')
        click.echo('  NEW: db_path = str(ProjectPaths.get_db_path("economy", "metabolic.db"))')
        click.echo("")
        click.echo("Add import: from nucleus.Z_Microkernel.organs.paths import ProjectPaths")
        click.echo("")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
