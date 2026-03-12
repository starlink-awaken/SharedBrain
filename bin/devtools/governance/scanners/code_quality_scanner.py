#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Code quality scanner - modification requires architecture review"
Summary: Scanner for code quality issues using ruff
Tags:
- governance
- scanner
- code-quality
- ruff
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Code Quality Scanner ≡ Scanner
# 内涵 ≝ {Code, Quality, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CodeQualityScanner)}
# 功能 ⊢ {Code_Quality, Quality_Scanner, Scanner_Init}
# =============================================================================


from __future__ import annotations

import json
import subprocess
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import ScanContext

from . import BaseScanner, Issue


class CodeQualityScanner(BaseScanner):
    """Scanner for code quality issues using ruff."""

    def __init__(self):
        super().__init__(name="code_quality_scanner")

    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Scan for code quality issues using ruff."""
        issues = []

        # Determine files to scan
        files = self._get_files_to_scan(context)

        if not files:
            return issues

        # Run ruff check with JSON output
        try:
            result = subprocess.run(
                ["ruff", "check", "--output-format=json", *files],
                capture_output=True,
                text=True,
                cwd=Path.cwd(),
            )

            # Parse ruff output
            if result.stdout:
                try:
                    ruff_results = json.loads(result.stdout)
                    for ruff_issue in ruff_results:
                        issue = self._convert_ruff_issue(ruff_issue)
                        issues.append(issue)
                except json.JSONDecodeError:
                    # JSON parsing failed, might be empty output
                    pass

        except FileNotFoundError:
            # Ruff not installed, return error issue
            issues.append(
                Issue(
                    id=str(uuid.uuid4()),
                    scanner="",
                    type="code_quality",
                    severity="critical",
                    file_path=".",
                    line_number=0,
                    description="ruff is not installed or not in PATH",
                    suggestion="Install ruff: pip install ruff",
                    context={"error": "ruff not found"},
                )
            )
        except (json.JSONDecodeError, ValueError, subprocess.SubprocessError, OSError) as e:
            issues.append(
                Issue(
                    id=str(uuid.uuid4()),
                    scanner="",
                    type="code_quality",
                    severity="high",
                    file_path=".",
                    line_number=0,
                    description=f"Error running ruff: {e}",
                    suggestion="Check ruff installation and configuration",
                    context={"error": str(e)},
                )
            )

        return issues

    def _get_files_to_scan(self, context: ScanContext) -> list[str]:
        """Get list of files to scan."""
        if context.changed_files:
            # Only scan changed files that are Python files
            return [f for f in context.changed_files if f.endswith(".py")]

        # Scan all Python files
        root = Path.cwd()
        py_files = list(root.rglob("*.py"))
        py_files = [f for f in py_files if not any(p.startswith(".") for p in f.parts)]

        # Skip test files and hook files for now
        py_files = [
            f
            for f in py_files
            if "test" not in f.name and f.parent.name != "tests" and "hooks" not in str(f)
        ]

        return [str(f) for f in py_files]

    def _convert_ruff_issue(self, ruff_issue: dict) -> Issue:
        """Convert ruff issue to governance Issue."""
        # Handle both old and new ruff output formats
        code_info = ruff_issue.get("code", {})
        if isinstance(code_info, str):
            # Old format: code is a string
            code = code_info
            category = code[0] if code else ""
        else:
            # New format: code is a dict
            code = code_info.get("code", "Unknown") if isinstance(code_info, dict) else "Unknown"
            category = code_info.get("category", "") if isinstance(code_info, dict) else ""

        # Map ruff severity to governance severity
        severity = self._map_severity(category)

        # Build suggestion based on ruff message
        message = ruff_issue.get("message", "")

        return Issue(
            id=str(uuid.uuid4()),
            scanner="",
            type="code_quality",
            severity=severity,
            file_path=ruff_issue.get("filename", ""),
            line_number=ruff_issue.get("location", {}).get("row", 0)
            if isinstance(ruff_issue.get("location"), dict)
            else ruff_issue.get("row", 0),
            description=f"{code}: {message}",
            suggestion=message,
            context={
                "ruff_code": code,
                "ruff_message": message,
                "ruff_category": category,
                "column": ruff_issue.get("location", {}).get("column", 0)
                if isinstance(ruff_issue.get("location"), dict)
                else ruff_issue.get("column", 0),
            },
        )

    def _map_severity(self, ruff_category: str) -> str:
        """Map ruff category to governance severity."""
        # Ruff categories: F, E, W, I, N, UP, B, C4, SIM, TID, ARG, PLC, PLE, PLR, PLW, PYI, PT, Q, RET, RSE, S, SLF, T10, T20, YTT
        critical_categories = []
        high_categories = ["F", "E", "S"]  # PyFlakes, pycodestyle Errors, Security
        medium_categories = [
            "W",
            "B",
            "UP",
            "ARG",
            "PLE",
            "PLR",
        ]  # Warnings, Bugbear, PyUpgrade, etc.

        if ruff_category in critical_categories:
            return "critical"
        elif ruff_category in high_categories:
            return "high"
        elif ruff_category in medium_categories:
            return "medium"
        else:
            return "low"
