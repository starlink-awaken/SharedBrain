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
# Migration Assistant ≡ Module
# 内涵 ≝ {Migration, Assistant}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MigrationAssistant)}
# 功能 ⊢ {Migration_Assistant, Init_Migration, Validate_Assistant}
# =============================================================================

"""
---
Type: Tool
Status: Active
Layer: Governance
Summary: Migration assistant for fixing architecture violations
---

Migration Assistant

Automated tool for fixing architecture violations with checkpoint/rollback
support and import updating.

Usage:
    python3 bin/devtools/governance/migration_assistant.py --scan
    python3 bin/devtools/governance/migration_assistant.py --fix-type DOC_MISPLACEMENT
    python3 bin/devtools/governance/migration_assistant.py --fix-all --dry-run
"""

import argparse
import logging
import shutil
import subprocess
from pathlib import Path

import click

from organs.D_Immunity.organs.static import ArchitectureValidator

_log = logging.getLogger(__name__)


class MigrationAssistant:
    """Automated migration assistant for fixing architecture violations."""

    def __init__(self, root_path: Path, dry_run: bool = False):
        self.root = root_path
        self.dry_run = dry_run
        self.validator = ArchitectureValidator(root_path=root_path)

    def create_checkpoint(self) -> str:
        """Create a git checkpoint before making changes.

        Returns:
            Commit hash of the checkpoint
        """
        try:
            # Check if there are uncommitted changes
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.root,
                capture_output=True,
                text=True,
                check=True,
            )

            if result.stdout.strip():
                # Create checkpoint commit
                subprocess.run(
                    ["git", "add", "-A"],
                    cwd=self.root,
                    check=True,
                )
                subprocess.run(
                    ["git", "commit", "-m", "[CHECKPOINT] Before migration"],
                    cwd=self.root,
                    check=True,
                )

            # Get current commit hash
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self.root,
                capture_output=True,
                text=True,
                check=True,
            )

            checkpoint = result.stdout.strip()
            _log.info(f"Created checkpoint: {checkpoint}")
            return checkpoint

        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to create checkpoint: {e}")
            raise

    def rollback(self, checkpoint: str) -> None:
        """Rollback to a previous checkpoint.

        Args:
            checkpoint: Commit hash to rollback to
        """
        try:
            subprocess.run(
                ["git", "reset", "--hard", checkpoint],
                cwd=self.root,
                check=True,
            )
            _log.info(f"Rolled back to checkpoint: {checkpoint}")
        except subprocess.CalledProcessError as e:
            _log.error(f"Failed to rollback: {e}")
            raise

    def fix_violation(self, violation) -> bool:
        """Fix a single violation.

        Args:
            violation: ArchitectureViolation to fix

        Returns:
            True if fixed successfully, False otherwise
        """
        violation_type = violation.violation_type

        if violation_type == "DOC_MISPLACEMENT":
            return self._fix_doc_misplacement(violation)
        elif violation_type == "TEST_COLOCATION":
            return self._fix_test_colocation(violation)
        elif violation_type == "SUBOPTIMAL_ORGANIZATION":
            return self._fix_suboptimal_organization(violation)
        else:
            _log.warning(f"No automated fix for {violation_type}")
            return False

    def _fix_doc_misplacement(self, violation) -> bool:
        """Fix documentation misplacement violation."""
        source = self.root / violation.file_path
        if not source.exists():
            _log.error(f"Source file not found: {source}")
            return False

        # Determine target path in docs/
        relative_path = source.relative_to(self.root)
        target = self.root / "docs" / relative_path.name

        _log.info(f"Moving {source} -> {target}")

        if not self.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))

        return True

    def _fix_test_colocation(self, violation) -> bool:
        """Fix test colocation violation."""
        source = self.root / violation.file_path
        if not source.exists():
            _log.error(f"Source file not found: {source}")
            return False

        # Determine target path in tests/
        relative_path = source.relative_to(self.root)
        target = self.root / "tests" / "unit" / relative_path

        _log.info(f"Moving {source} -> {target}")

        if not self.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))

        return True

    def _fix_suboptimal_organization(self, violation) -> bool:
        """Fix suboptimal organization violation."""
        source = self.root / violation.file_path
        if not source.exists():
            _log.error(f"Source file not found: {source}")
            return False

        # For now, just log - would need more context to fix
        _log.info(f"Manual review needed for: {source}")
        return False

    def batch_fix(self, violation_type: str | None = None) -> dict:
        """Fix multiple violations of a specific type.

        Args:
            violation_type: Type of violations to fix, or None for all

        Returns:
            Dictionary with fix statistics
        """
        result = self.validator.validate_all()
        violations = result.violations

        if violation_type:
            violations = [v for v in violations if v.violation_type == violation_type]

        stats = {"total": len(violations), "fixed": 0, "failed": 0, "skipped": 0}

        for violation in violations:
            try:
                if self.fix_violation(violation):
                    stats["fixed"] += 1
                else:
                    stats["skipped"] += 1
            except (KeyError, AttributeError) as e:
                _log.error(f"Failed to fix {violation.violation_id}: {e}")
                stats["failed"] += 1

        return stats


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Migration assistant for architecture fixes")
    parser.add_argument("--scan", action="store_true", help="Scan for violations")
    parser.add_argument("--fix-type", help="Fix violations of specific type")
    parser.add_argument("--fix-all", action="store_true", help="Fix all violations")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without applying")
    parser.add_argument("--checkpoint", help="Create checkpoint before fixing")
    parser.add_argument("--rollback", help="Rollback to checkpoint")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="[%(levelname)s] %(message)s",
    )

    # Find project root
    root = Path(__file__).parent.parent.parent

    # Initialize assistant
    assistant = MigrationAssistant(root_path=root, dry_run=args.dry_run)

    # Handle commands
    if args.rollback:
        assistant.rollback(args.rollback)
        return

    if args.checkpoint:
        checkpoint = assistant.create_checkpoint()
        click.echo(f"Checkpoint created: {checkpoint}")
        return

    if args.scan:
        result = assistant.validator.validate_all()
        click.echo(f"\nFound {len(result.violations)} violations:")
        for v in result.violations:
            click.echo(f"  - {v.violation_type}: {v.file_path}")
        return

    if args.fix_type:
        stats = assistant.batch_fix(violation_type=args.fix_type)
        click.echo(f"\nFixed {stats['fixed']}/{stats['total']} violations")
        click.echo(f"Skipped: {stats['skipped']}, Failed: {stats['failed']}")
        return

    if args.fix_all:
        stats = assistant.batch_fix()
        click.echo(f"\nFixed {stats['fixed']}/{stats['total']} violations")
        click.echo(f"Skipped: {stats['skipped']}, Failed: {stats['failed']}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
