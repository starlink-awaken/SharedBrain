from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Format fixer - modification requires architecture review"
Summary: Fixer for code formatting issues using black
Tags:
- governance
- fixer
- format
- black
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Format Fixer ≡ Module
# 内涵 ≝ {Format, Fixer}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, FormatFixer)}
# 功能 ⊢ {Format_Fixer, Init_Format, Validate_Fixer}
# =============================================================================


import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import Issue

from . import BaseFixer, FixResult


class FormatFixer(BaseFixer):
    """Fixer for code formatting issues using black."""

    def __init__(self):
        super().__init__(name="format_fixer")

    def _can_fix_issue(self, issue: Issue) -> bool:
        """Check if issue can be fixed."""
        # Format fixer handles all Python files
        return issue.file_path.endswith(".py")

    def _do_fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Fix formatting issue using black."""
        from . import FixResult

        file_path = Path(issue.file_path)

        # Read file content for rollback
        try:
            original_content = file_path.read_text(encoding="utf-8")
        except OSError as e:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Failed to read file: {e}",
            )

        # Check if file needs formatting
        try:
            check_result = subprocess.run(
                ["black", "--check", "--quiet", str(file_path)],
                capture_output=True,
                text=True,
                cwd=Path.cwd(),
            )

            # If file is already formatted, no fix needed
            if check_result.returncode == 0:
                return FixResult(
                    success=False,
                    issue_id=issue.id,
                    fixer="",
                    error="File is already formatted",
                )

        except FileNotFoundError:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error="black is not installed or not in PATH",
            )
        except (subprocess.SubprocessError, OSError) as e:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Error checking format with black: {e}",
            )

        # Try to format with black
        try:
            subprocess.run(
                ["black", str(file_path)],
                capture_output=True,
                text=True,
                cwd=Path.cwd(),
            )

            # Read new content after formatting
            fixed_content = (
                file_path.read_text(encoding="utf-8") if not dry_run else original_content
            )

            # Check if formatting was applied
            if fixed_content == original_content:
                return FixResult(
                    success=False,
                    issue_id=issue.id,
                    fixer="",
                    error="No formatting changes were applied",
                )

            # Save rollback data
            rollback_data = {"original_content": original_content}

            # Revert if dry run
            if dry_run:
                file_path.write_text(original_content, encoding="utf-8")
                return FixResult(
                    success=True,
                    issue_id=issue.id,
                    fixer="",
                    changes_made=["Applied black formatting"],
                    rollback_data=rollback_data,
                )

            return FixResult(
                success=True,
                issue_id=issue.id,
                fixer="",
                changes_made=["Applied black formatting"],
                rollback_data=rollback_data,
            )

        except FileNotFoundError:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error="black is not installed or not in PATH",
            )
        except (OSError, subprocess.SubprocessError) as e:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Error running black: {e}",
                rollback_data={"original_content": original_content},
            )

    def _do_revert(self, fix_result: FixResult) -> bool:
        """Revert a previously applied fix."""
        rollback_data = fix_result.rollback_data
        if "original_content" not in rollback_data:
            return False

        # We need the file path to revert
        # For now, we'll return False as we need more context
        # In a real implementation, we'd store the file path in the issue or fix result
        return False
