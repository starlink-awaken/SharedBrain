#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Code quality fixer - modification requires architecture review"
Summary: Fixer for code quality issues using ruff
Tags:
- governance
- fixer
- code-quality
- ruff
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Code Quality Fixer ≡ Module
# 内涵 ≝ {Code, Quality, Fixer}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CodeQualityFixer)}
# 功能 ⊢ {Code_Quality, Quality_Fixer, Fixer_Init}
# =============================================================================


from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import Issue

from . import BaseFixer, FixResult


class CodeQualityFixer(BaseFixer):
    """Fixer for code quality issues using ruff."""

    def __init__(self):
        super().__init__(name="code_quality_fixer")

    def _can_fix_issue(self, issue: Issue) -> bool:
        """Check if issue can be fixed."""
        return issue.type == "code_quality" and self._is_fixable_ruff_code(issue)

    def _do_fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Fix code quality issue using ruff."""
        from . import FixResult

        file_path = Path(issue.file_path)

        # Read file content for rollback
        try:
            original_content = file_path.read_text(encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Failed to read file: {e}",
            )

        # Try to fix with ruff
        try:
            result = subprocess.run(
                [
                    "ruff",
                    "check",
                    str(file_path),
                    "--fix",
                    "--fix-only",
                    "--output-format=json",
                ],
                capture_output=True,
                text=True,
                cwd=Path.cwd(),
            )

            # Read new content after fix
            fixed_content = (
                file_path.read_text(encoding="utf-8") if not dry_run else original_content
            )

            # Parse ruff output to see what was fixed
            fixes = self._parse_ruff_output(result.stdout, result.stderr)

            # Check if anything was fixed
            if fixed_content == original_content and not fixes:
                return FixResult(
                    success=False,
                    issue_id=issue.id,
                    fixer="",
                    error="No fixes were applied by ruff",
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
                    changes_made=fixes,
                    rollback_data=rollback_data,
                )

            return FixResult(
                success=True,
                issue_id=issue.id,
                fixer="",
                changes_made=fixes,
                rollback_data=rollback_data,
            )

        except FileNotFoundError:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error="ruff is not installed or not in PATH",
            )
        except Exception as e:  # noqa: BLE001
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Error running ruff: {e}",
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

    def _is_fixable_ruff_code(self, issue: Issue) -> bool:
        """Check if the issue can be fixed by ruff."""
        ruff_code = issue.context.get("ruff_code", "")

        # Some ruff codes are not auto-fixable
        non_fixable_codes = ["F401", "E501"]  # Unused imports, line too long

        if ruff_code in non_fixable_codes:
            return False

        return True

    def _parse_ruff_output(self, stdout: str, stderr: str) -> list[str]:
        """Parse ruff output to get list of fixes."""
        fixes = []

        # Try to parse JSON output
        if stdout:
            try:
                results = json.loads(stdout)
                for result in results:
                    message = result.get("message", "Auto-fix")
                    code = result.get("code", {}).get("code", "Unknown")
                    fixes.append(f"{code}: {message}")
            except json.JSONDecodeError:
                # JSON parsing failed, use stderr
                pass

        # Parse stderr for fix messages
        if stderr:
            lines = stderr.strip().split("\n")
            for line in lines:
                if "Fixed" in line or "fixed" in line:
                    fixes.append(line)

        if not fixes:
            fixes.append("Applied ruff auto-fixes")

        return fixes
