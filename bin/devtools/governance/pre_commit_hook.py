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
# Pre Commit Hook ≡ Module
# 内涵 ≝ {Pre, Commit, Hook}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, PreCommitHook)}
# 功能 ⊢ {Pre_Commit, Commit_Hook, Hook_Init}
# =============================================================================

"""
---
Type: Hook
Status: Active
Layer: Governance
Summary: Pre-commit hook for architecture validation
---

Pre-Commit Hook

Git pre-commit hook that validates staged files against architecture rules.
Blocks commits with critical violations (TL4+) and warns on medium violations (TL3).

Installation:
    ln -s ../../bin/devtools/governance/pre_commit_hook.py .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit

Usage:
    Runs automatically on git commit
    Bypass with: git commit --no-verify
"""

import subprocess
import sys
from pathlib import Path

import click

from organs.D_Immunity.organs import AuditLedger
from organs.D_Immunity.organs.static import ArchitectureValidator


def get_staged_files() -> list[Path]:
    """Get list of staged Python files.

    Returns:
        List of Path objects for staged .py files
    """
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
            capture_output=True,
            text=True,
            check=True,
        )

        files = []
        for line in result.stdout.strip().split("\n"):
            if line and line.endswith(".py"):
                files.append(Path(line))

        return files

    except subprocess.CalledProcessError:
        return []


def main():
    """Main entry point."""
    # Find project root
    root = Path.cwd()

    # Get staged files
    staged_files = get_staged_files()

    if not staged_files:
        # No Python files staged, allow commit
        sys.exit(0)

    click.echo(f"🔍 Validating {len(staged_files)} staged Python files...")

    # --- [RFC-032] Debt Gating: Entropy Control ---
    total_debts = 0
    for file_path in staged_files:
        try:
            content = file_path.read_text(encoding="utf-8")
            import re

            debts = len(re.findall(r"TODO|FIXME|XXX", content, re.IGNORECASE))
            total_debts += debts
        except (OSError, UnicodeDecodeError):
            pass

    if total_debts > 0:
        click.echo(
            f"⚠️  [Debt Gating] Detected {total_debts} technical debts (TODO/FIXME/XXX) in staged files."
        )
        if total_debts > 5:
            click.echo(
                "❌ COMMIT BLOCKED: System entropy too high. Please resolve technical debts before committing new code."
            )
            click.echo("💡 Hint: You are in 'Final Reality Singularity'. No new TODOs are allowed.")
            sys.exit(1)

    # Initialize validator
    try:
        audit_ledger = AuditLedger()
        validator = ArchitectureValidator(root_path=root, immunity_guard=None)
    except (OSError, ImportError, ValueError) as e:
        click.echo(f"⚠️  Warning: Failed to initialize validator: {e}")
        click.echo("⚠️  Allowing commit (fail-open)")
        sys.exit(0)

    # Validate staged files
    all_violations = []
    for file_path in staged_files:
        try:
            violations = validator.validate_file(file_path)
            all_violations.extend(violations)
        except (OSError, SyntaxError, ValueError) as e:
            click.echo(f"⚠️  Warning: Failed to validate {file_path}: {e}")

    if not all_violations:
        click.echo("✅ No violations found. Commit allowed.")
        sys.exit(0)

    # Group violations by threat level
    by_threat_level = {}
    for v in all_violations:
        by_threat_level.setdefault(v.threat_level, []).append(v)

    # Check for critical violations (TL5)
    if 5 in by_threat_level:
        click.echo(f"\n❌ COMMIT BLOCKED: {len(by_threat_level[5])} critical violations (TL5)")
        for v in by_threat_level[5]:
            click.echo(f"   - {v.file_path}: {v.description}")
            if v.fix_instructions:
                click.echo(f"     Fix: {v.fix_instructions}")

        # Log bypass attempt
        audit_ledger.log_action(
            actor="pre-commit-hook",
            action="COMMIT_BLOCKED",
            resource="staged_files",
            result="TL5_VIOLATIONS",
            details={"violation_count": len(by_threat_level[5])},
        )

        sys.exit(1)

    # Check for high violations (TL4)
    if 4 in by_threat_level:
        click.echo(f"\n❌ COMMIT BLOCKED: {len(by_threat_level[4])} high violations (TL4)")
        for v in by_threat_level[4]:
            click.echo(f"   - {v.file_path}: {v.description}")
            if v.fix_instructions:
                click.echo(f"     Fix: {v.fix_instructions}")

        # Log bypass attempt
        audit_ledger.log_action(
            actor="pre-commit-hook",
            action="COMMIT_BLOCKED",
            resource="staged_files",
            result="TL4_VIOLATIONS",
            details={"violation_count": len(by_threat_level[4])},
        )

        sys.exit(1)

    # Warn on medium violations (TL3)
    if 3 in by_threat_level:
        click.echo(f"\n⚠️  WARNING: {len(by_threat_level[3])} medium violations (TL3)")
        for v in by_threat_level[3]:
            click.echo(f"   - {v.file_path}: {v.description}")

        response = input("\nProceed with commit? [y/N]: ")
        if response.lower() != "y":
            click.echo("Commit cancelled.")
            sys.exit(1)

    # Info on low violations (TL1-2)
    low_count = len(by_threat_level.get(2, [])) + len(by_threat_level.get(1, []))
    if low_count > 0:
        click.echo(f"\nℹ️  Info: {low_count} low-priority violations (TL1-2)")
        click.echo("   Consider fixing these when convenient.")

    click.echo("\n✅ Commit allowed.")
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        click.echo(f"⚠️  Warning: Pre-commit hook failed: {e}")
        click.echo("⚠️  Allowing commit (fail-open)")
        sys.exit(0)
