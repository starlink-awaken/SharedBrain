#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Metadata fixer - modification requires architecture review"
Summary: Fixer for YAML frontmatter issues in organs and Z-Core files
Tags:
- governance
- fixer
- metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metadata Fixer ≡ Module
# 内涵 ≝ {Metadata, Fixer}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MetadataFixer)}
# 功能 ⊢ {Metadata_Fixer, Init_Metadata, Validate_Fixer}
# =============================================================================


from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import Issue

from . import BaseFixer, FixResult

# Default values for different layers
DEFAULT_VALUES = {
    "L0-Genome": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Constraint": "[!!] Genome layer documents define basic system assumptions, require architecture review",
    },
    "L1-Intent": {
        "Type": "Strategy",
        "Status": "ACTIVE",
        "Constraint": "[!!] Intent layer documents define system vision and roadmap, require strategy review",
    },
    "L2-Law": {
        "Type": "Law",
        "Status": "ACTIVE",
        "Constraint": "[!!] Law layer documents define system behavior rules, require legal revision process",
    },
}


# File type mappings
TYPE_MAPPINGS = {
    "R0-": "Knowledge",
    "R1-": "Strategy",
    "R2-": "Law",
    "COMPUTE_FRAMEWORK": "Framework",
    "HIVE_WISDOM": "Knowledge",
}


class MetadataFixer(BaseFixer):
    """Fixer for YAML frontmatter issues."""

    def __init__(self):
        super().__init__(name="metadata_fixer")

    def _can_fix_issue(self, issue: Issue) -> bool:
        """Check if issue can be fixed."""
        return issue.type == "yaml_metadata"

    def _do_fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        """Fix YAML metadata issue."""
        from . import FixResult

        file_path = Path(issue.file_path)

        # Read file content
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error=f"Failed to read file: {e}",
            )

        # Determine required fields
        required_fields = self._get_required_fields(file_path)
        current_fields = self._extract_yaml_fields(content)

        # Check what fields are missing
        missing_fields = [f for f in required_fields if f not in current_fields]

        if not missing_fields:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error="No missing fields found (issue already resolved?)",
            )

        # Build fixes
        fixes = []
        for field in missing_fields:
            value = self._get_default_value(field, file_path)
            fixes.append(f"{field}: {value}")

        # Generate new YAML frontmatter
        yaml_frontmatter = self._update_yaml_frontmatter(content, missing_fields, file_path)

        if yaml_frontmatter is None:
            return FixResult(
                success=False,
                issue_id=issue.id,
                fixer="",
                error="Failed to update YAML frontmatter",
            )

        # Update file content
        new_content = content

        # Check if YAML frontmatter exists
        yaml_match = re.match(r"^---\n(.*?)\n---", new_content, re.DOTALL)
        if yaml_match:
            # Replace existing frontmatter
            new_content = yaml_frontmatter + new_content[yaml_match.end() :]
        else:
            # Add new frontmatter at the beginning
            new_content = yaml_frontmatter + "\n" + new_content

        # Save rollback data
        rollback_data = {"original_content": content}

        # Apply fix (or simulate for dry run)
        if not dry_run:
            try:
                file_path.write_text(new_content, encoding="utf-8")
            except Exception as e:  # noqa: BLE001
                return FixResult(
                    success=False,
                    issue_id=issue.id,
                    fixer="",
                    error=f"Failed to write file: {e}",
                    rollback_data=rollback_data,
                )

        return FixResult(
            success=True,
            issue_id=issue.id,
            fixer="",
            changes_made=[f"Added YAML fields: {', '.join(missing_fields)}"],
            rollback_data=rollback_data,
        )

    def _do_revert(self, fix_result: FixResult) -> bool:
        """Revert a previously applied fix."""
        rollback_data = fix_result.rollback_data
        if "original_content" not in rollback_data:
            return False

        # Get file path from issue (we need to track this)
        # For now, we'll return False as we need more context
        # In a real implementation, we'd store the file path in the rollback data
        return False

    def _get_required_fields(self, file_path: Path) -> list[str]:
        """Get required fields for a file based on its path."""
        path_str = str(file_path)
        if "/organs/" in path_str:
            return ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"]
        elif "/Z-Core/" in path_str:
            return ["Type", "Status", "Version", "Owner", "Layer", "Constraint", "Summary", "Tags"]
        else:
            return ["Type", "Status"]

    def _extract_yaml_fields(self, content: str) -> list[str]:
        """Extract field names from YAML frontmatter."""
        yaml_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not yaml_match:
            return []

        yaml_text = yaml_match.group(1)
        fields = re.findall(r"^(\w+):", yaml_text, re.MULTILINE)
        return fields

    def _get_default_value(self, field: str, file_path: Path) -> str:
        """Get default value for a field."""
        layer = self._infer_layer(file_path)
        if layer and layer in DEFAULT_VALUES and field in DEFAULT_VALUES[layer]:
            return DEFAULT_VALUES[layer][field]

        # File-specific defaults
        if field == "Type":
            # Infer from file name or path
            for prefix, type_val in TYPE_MAPPINGS.items():
                if prefix in file_path.name:
                    return type_val
            if "/organs/" in str(file_path):
                return "Organ"
            return "Knowledge"
        elif field == "Status":
            return "ACTIVE"
        elif field == "Version":
            return "1.0.0"
        elif field == "Owner":
            return "@Prime"
        elif field == "Layer":
            return layer or "L4"
        elif field == "Constraint":
            return "[!!] Auto-generated metadata - review and update"
        elif field == "Summary":
            return f"Documentation for {file_path.name}"
        elif field == "Tags":
            tags = self._infer_tags(file_path)
            return "\n- " + "\n- ".join(tags)

        return "unknown"

    def _infer_layer(self, file_path: Path) -> str | None:
        """Infer Layer from file path."""
        path_str = str(file_path)
        if "L0-Genome" in path_str:
            return "L0-Genome"
        elif "L1-Intent" in path_str:
            return "L1-Intent"
        elif "L2-Law" in path_str:
            return "L2-Law"
        elif "/organs/" in path_str:
            return "L4"
        return None

    def _infer_tags(self, file_path: Path) -> list[str]:
        """Infer tags from file path and name."""
        tags = []
        filename = file_path.name.lower()
        str(file_path).lower()

        # Layer-based default tags
        layer = self._infer_layer(file_path)
        if layer == "L0-Genome":
            tags.extend(["genome", "ontology"])
        elif layer == "L1-Intent":
            tags.extend(["intent", "strategy", "vision"])
        elif layer == "L2-Law":
            tags.extend(["law", "rule", "governance"])

        # File name patterns
        if "axiom" in filename or "ax01" in filename:
            tags.append("axiom")
        if "protocol" in filename:
            tags.append("protocol")
        if "constitution" in filename:
            tags.append("constitution")
        if "law" in filename:
            tags.append("law")
        if "genesis" in filename:
            tags.append("genesis")
        if "ethics" in filename:
            tags.append("ethics")
        if "security" in filename:
            tags.append("security")
        if "governance" in filename:
            tags.append("governance")
        if "architecture" in filename:
            tags.append("architecture")

        # Remove duplicates
        return list(dict.fromkeys(tags))

    def _update_yaml_frontmatter(
        self, content: str, missing_fields: list[str], file_path: Path
    ) -> str | None:
        """Update YAML frontmatter with missing fields."""
        yaml_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)

        if not yaml_match:
            # Create new frontmatter
            lines = ["---"]
            for field in missing_fields:
                value = self._get_default_value(field, file_path)
                if field == "Tags":
                    lines.append(f"{field}:")
                    lines.append(value)
                else:
                    lines.append(f"{field}: {value}")
            lines.append("---")
            return "\n".join(lines)

        # Update existing frontmatter
        yaml_text = yaml_match.group(1)
        lines = ["---"]

        # Add existing fields
        existing_fields = set()
        for line in yaml_text.split("\n"):
            if line and not line.startswith(" "):  # New field
                if ":" in line:
                    field = line.split(":")[0]
                    existing_fields.add(field)
            lines.append(line)

        # Add missing fields
        for field in missing_fields:
            if field not in existing_fields:
                value = self._get_default_value(field, file_path)
                if field == "Tags":
                    lines.append(f"{field}:")
                    lines.append(value)
                else:
                    lines.append(f"{field}: {value}")

        lines.append("---")
        return "\n".join(lines)
