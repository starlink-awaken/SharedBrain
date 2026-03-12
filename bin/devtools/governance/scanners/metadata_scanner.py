#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Metadata scanner - modification requires architecture review"
Summary: Scanner for YAML frontmatter validation in organs and Z-Core files
Tags:
- governance
- scanner
- metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metadata Scanner ≡ Scanner
# 内涵 ≝ {Metadata, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MetadataScanner)}
# 功能 ⊢ {Metadata_Scanner, Init_Metadata, Validate_Scanner}
# =============================================================================


from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import ScanContext

from . import BaseScanner, Issue

# Required fields for different file types
REQUIRED_FIELDS = {
    "organs": ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"],
    "zcore": ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"],
    "docs": ["Type", "Status"],
}


class MetadataScanner(BaseScanner):
    """Scanner for YAML frontmatter validation."""

    def __init__(self):
        super().__init__(name="metadata_scanner")

    def _do_scan(self, context: ScanContext) -> list[Issue]:
        """Scan for YAML metadata issues."""
        issues = []

        # Find all markdown files
        root = Path.cwd()
        md_files = list(root.rglob("*.md"))
        md_files = [f for f in md_files if not any(p.startswith(".") for p in f.parts)]

        # Filter to only files that should be checked
        md_files = [f for f in md_files if self._should_check_file(f)]

        # Check each file
        for md_file in md_files:
            is_valid, errors = self._check_yaml_frontmatter(md_file)
            if not is_valid:
                issues.append(
                    Issue(
                        id=str(uuid.uuid4()),
                        scanner="",
                        type="yaml_metadata",
                        severity=self._determine_severity(errors),
                        file_path=str(md_file.relative_to(root)),
                        line_number=1,
                        description="; ".join(errors),
                        suggestion="Run 'python3 bin/devtools/fix_organs_metadata.py' for organs/ or 'python3 bin/devtools/fix_zcore_metadata.py' for Z-Core/",
                        context={"file_type": self._get_file_type(md_file)},
                    )
                )

        return issues

    def _should_check_file(self, file_path: Path) -> bool:
        """Determine if a file should be checked for YAML metadata."""
        path_str = str(file_path)

        # Only check files in organs/ and Z-Core/
        if "/organs/" not in path_str and "/Z-Core/" not in path_str:
            return False

        # Check if we should scan this file based on context
        # (This will be handled by should_scan_file in BaseScanner)
        return True

    def _check_yaml_frontmatter(self, file_path: Path) -> tuple[bool, list[str]]:
        """Check if file has valid YAML frontmatter."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            return False, [f"Failed to read: {e}"]

        # Check for YAML frontmatter
        frontmatter_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not frontmatter_match:
            return False, ["Missing YAML frontmatter"]

        # Parse fields
        frontmatter = frontmatter_match.group(1)
        fields = re.findall(r"^(\w+):", frontmatter, re.MULTILINE)

        # Determine required fields based on path
        required = self._get_required_fields(file_path)

        # Check for missing fields
        missing = [f for f in required if f not in fields]
        if missing:
            return False, [f"Missing fields: {', '.join(missing)}"]

        return True, []

    def _get_required_fields(self, file_path: Path) -> list[str]:
        """Get required fields for a file based on its path."""
        path_str = str(file_path)
        if "/organs/" in path_str:
            return REQUIRED_FIELDS.get("organs", REQUIRED_FIELDS["docs"])
        elif "/Z-Core/" in path_str:
            return REQUIRED_FIELDS.get("zcore", REQUIRED_FIELDS["docs"])
        else:
            return REQUIRED_FIELDS.get("docs", REQUIRED_FIELDS["docs"])

    def _get_file_type(self, file_path: Path) -> str:
        """Get file type for context."""
        path_str = str(file_path)
        if "/organs/" in path_str:
            return "organs"
        elif "/Z-Core/" in path_str:
            return "zcore"
        else:
            return "docs"

    def _determine_severity(self, errors: list[str]) -> str:
        """Determine severity based on error types."""
        for error in errors:
            if "Missing YAML frontmatter" in error:
                return "critical"
            if "Missing fields" in error:
                return "high"
        return "medium"
