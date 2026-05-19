from __future__ import annotations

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
# Compile Rules ≡ Module
# 内涵 ≝ {Compile, Rules}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, CompileRules)}
# 功能 ⊢ {Compile_Rules, Init_Compile, Validate_Rules}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L2
Constraint: "[!!] 仅用于解析 L2-Law 文件，不得修改原始文件"
Summary: '统一约束系统编译器：解析 nucleus/Z-Core/L2-Law/ 中的 Markdown 文件，提取结构化约束、JSON 模式和规则元数据，生成 rule_matrix.json'
Tags:
- compiler
- law
- constraint
- rule-matrix
---

Rule Matrix Compiler for SharedBrain B-OS.

This tool scans all Markdown files in `nucleus/Z-Core/L2-Law/rules/`,
extracts YAML frontmatter, constraints, JSON schemas, and rule metadata,
then compiles them into a unified `rule_matrix.json` artifact.

Usage:
    python bin/devtools/compile_rules.py [--output OUTPUT_FILE] [--evidence EVIDENCE_PATH]

Output:
    - rule_matrix.json: Compiled rule matrix in JSON format
    - .sisyphus/evidence/task-4-rule-matrix.json: Evidence file (if --evidence not specified)

The compiler gracefully handles malformed markdown or missing schema blocks.
"""

import json
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import click
import yaml

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class RuleMatrixCompiler:
    """Compiler for L2-Law Markdown files."""

    def __init__(self, law_dir: Path, output_file: Path, evidence_file: Path | None = None):
        """
        Initialize compiler.

        Args:
            law_dir: Path to L2-Law rules directory (should contain .md files)
            output_file: Path to output JSON file
            evidence_file: Optional path to evidence file (for Sisyphus)
        """
        self.law_dir = law_dir
        self.output_file = output_file
        self.evidence_file = evidence_file
        self.rules = {}  # Compiled rules dictionary

    def scan_law_files(self) -> list[Path]:
        """Scan for all Markdown files in law directory."""
        if not self.law_dir.exists():
            raise FileNotFoundError(f"Law directory not found: {self.law_dir}")

        md_files = list(self.law_dir.glob("*.md"))
        logger.info(f"Found {len(md_files)} Markdown files in {self.law_dir}")
        return md_files

    def parse_file(self, file_path: Path) -> dict[str, Any]:
        """
        Parse a single Markdown file and extract structured information.

        Returns:
            Dictionary containing parsed metadata, constraints, schemas, etc.
        """
        content = file_path.read_text(encoding="utf-8")

        # Extract components
        metadata = self.extract_yaml_frontmatter(content)
        constraints = self.extract_constraints(content)
        json_schemas = self.extract_json_schemas(content)
        classification = self.extract_classification(file_path.name)

        return {
            "file": str(file_path.relative_to(self.law_dir.parent.parent.parent)),
            "metadata": metadata,
            "classification": classification,
            "constraints": constraints,
            "json_schemas": json_schemas,
            "excerpt": self.get_excerpt(content, 200),  # First 200 chars as excerpt
        }

    def extract_yaml_frontmatter(self, content: str) -> dict[str, Any]:
        """
        Extract YAML frontmatter block between --- delimiters.

        Returns empty dict if not found.
        """
        # Match pattern: ---\nYAML content\n---
        pattern = r"^---\s*\n(.*?)\n---\s*\n"
        match = re.search(pattern, content, re.DOTALL | re.MULTILINE)

        if not match:
            logger.warning("No YAML frontmatter found")
            return {}

        yaml_content = match.group(1)
        metadata = {}
        # Try YAML parsing first
        try:
            metadata = yaml.safe_load(yaml_content)
            if metadata is None:
                metadata = {}
            return metadata
        except yaml.YAMLError as e:
            logger.warning(f"YAML parsing error, falling back to simple parser: {e}")
            # Fallback to simple key-value parser
            lines = yaml_content.split("\n")
            current_key = None
            current_value = []
            for line in lines:
                # Skip empty lines
                if not line.strip():
                    continue
                # Check for key: value pattern
                key_match = re.match(r"^(\w+):\s*(.*)$", line)
                if key_match:
                    # Save previous key-value pair
                    if current_key is not None:
                        metadata[current_key] = "\n".join(current_value).strip()
                    current_key = key_match.group(1)
                    current_value = (
                        [key_match.group(2).strip()] if key_match.group(2).strip() else []
                    )
                else:
                    # Continuation line for previous key
                    if current_key is not None:
                        current_value.append(line.strip())
            # Save last key-value pair
            if current_key is not None:
                metadata[current_key] = "\n".join(current_value).strip()
            # Convert Tags string to list if it looks like a list
            if "Tags" in metadata and isinstance(metadata["Tags"], str):
                tags_str = metadata["Tags"]
                # Parse bullet points or comma separated
                if tags_str.startswith("-"):
                    tags = []
                    for tag_line in tags_str.split("\n"):
                        if tag_line.strip().startswith("-"):
                            tag = tag_line.strip()[1:].strip()
                            if tag:
                                tags.append(tag)
                    metadata["Tags"] = tags
            return metadata

    def extract_constraints(self, content: str) -> list[dict[str, Any]]:
        """
        Extract constraints from markdown content.

        Looks for:
        1. Constraint matrix tables (markdown tables with |)
        2. Bullet points containing [!!], [!], [?]
        3. Lines containing "Constraint:" outside frontmatter

        Returns list of constraint objects.
        """
        constraints = []

        # Remove YAML frontmatter to avoid parsing metadata constraint
        content_no_frontmatter = re.sub(
            r"^---\s*\n.*?\n---\s*\n", "", content, flags=re.DOTALL | re.MULTILINE
        )

        # 1. Constraint matrix tables
        # Look for markdown tables that might be constraint matrices
        # Simple pattern: find tables with headers containing "标识", "描述", "级别"
        # or "Constraint", "Description", "Level"
        table_pattern = r"(\|.*?\|\n)((?:\|.*?\|\n)+)"
        tables = re.finditer(table_pattern, content_no_frontmatter, re.MULTILINE)

        for table_match in tables:
            header_row = table_match.group(1).strip()
            # Check if header contains constraint-related keywords
            constraint_keywords = [
                "标识",
                "描述",
                "级别",
                "Constraint",
                "Description",
                "Level",
                "优先级",
            ]
            if any(keyword in header_row for keyword in constraint_keywords):
                # Parse table rows
                rows = table_match.group(0).strip().split("\n")
                if len(rows) >= 2:
                    constraints.append(
                        {
                            "type": "constraint_matrix",
                            "raw_table": table_match.group(0).strip(),
                            "row_count": len(rows) - 1,  # exclude header
                        }
                    )

        # 2. Bullet points with constraint markers
        bullet_pattern = r"^[-*]\s+(.*?)(?=\n|$)"
        bullets = re.finditer(bullet_pattern, content_no_frontmatter, re.MULTILINE)

        for bullet_match in bullets:
            bullet_text = bullet_match.group(1)
            # Check for constraint markers
            if re.search(r"\[!!\]|\[!\]|\[\?\]|Constraint:", bullet_text):
                constraints.append({"type": "bullet_constraint", "text": bullet_text.strip()})

        # 3. Lines containing "Constraint:" (outside frontmatter already removed)
        constraint_line_pattern = r"^.*Constraint:\s*(.*?)$"
        lines = re.finditer(
            constraint_line_pattern, content_no_frontmatter, re.MULTILINE | re.IGNORECASE
        )

        for line_match in lines:
            constraint_text = line_match.group(1).strip()
            if constraint_text:
                constraints.append({"type": "explicit_constraint", "text": constraint_text})

        return constraints

    def extract_json_schemas(self, content: str) -> list[dict[str, Any]]:
        """
        Extract JSON schema blocks from markdown.

        Looks for code blocks marked with ```json or ```schema.
        Returns list of parsed JSON objects (if valid) or raw strings.
        """
        schemas = []

        # Pattern to match ```json ... ``` or ```schema ... ```
        # Also handles language variants like ```json5
        pattern = r"```(?:json|schema)\s*\n(.*?)\n```"
        matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)

        for match in matches:
            json_text = match.group(1).strip()
            try:
                parsed = json.loads(json_text)
                schemas.append({"type": "json_schema", "parsed": parsed, "raw": json_text})
            except json.JSONDecodeError:
                # Store as raw text if not valid JSON
                schemas.append({"type": "json_schema_raw", "raw": json_text})

        return schemas

    def extract_classification(self, filename: str) -> dict[str, str]:
        """
        Extract classification from filename.

        Expected pattern: R2-ACT-SYS-CE01-law_29_command_standard.md

        Returns dict with prefix, domain, name components.
        """
        # Remove .md extension
        basename = filename[:-3] if filename.endswith(".md") else filename

        # Split by hyphens and underscores
        parts = re.split(r"[-_]", basename)

        classification = {"filename": filename, "full_name": basename}

        # Try to parse prefix (e.g., R2)
        if len(parts) > 0:
            classification["prefix"] = parts[0]

        # Try to parse domain (e.g., ACT-SYS-CE01)
        if len(parts) > 1:
            # Combine next parts until we hit 'law' or similar
            domain_parts = []
            for i in range(1, len(parts)):
                if parts[i] in ["law", "protocol", "standard", "rule"]:
                    break
                domain_parts.append(parts[i])
            if domain_parts:
                classification["domain"] = "-".join(domain_parts)

        # Try to extract numeric law ID if present (e.g., law_29)
        law_match = re.search(r"law_(\d+)", basename, re.IGNORECASE)
        if law_match:
            classification["law_id"] = law_match.group(1)

        # Try to extract descriptive name
        # Find part after 'law_XX_' or similar
        name_match = re.search(r"(?:law_\d+_|protocol_|standard_)(.+)", basename, re.IGNORECASE)
        if name_match:
            classification["descriptive_name"] = name_match.group(1).replace("_", " ")

        return classification

    def get_excerpt(self, content: str, length: int = 200) -> str:
        """Get excerpt from content (after frontmatter)."""
        # Remove frontmatter
        content_no_frontmatter = re.sub(
            r"^---\s*\n.*?\n---\s*\n", "", content, flags=re.DOTALL | re.MULTILINE
        )
        # Get first non-empty lines
        lines = content_no_frontmatter.strip().split("\n")
        excerpt_lines = []
        char_count = 0

        for line in lines:
            if char_count + len(line) > length:
                break
            if line.strip():
                excerpt_lines.append(line)
                char_count += len(line)

        return "\n".join(excerpt_lines[:5])  # Limit to 5 lines

    def compile(self) -> dict[str, Any]:
        """Compile all law files into rule matrix."""
        md_files = self.scan_law_files()

        if not md_files:
            logger.warning("No Markdown files found to compile")
            return {"rules": {}}

        for i, file_path in enumerate(md_files, 1):
            try:
                logger.info(f"Parsing [{i}/{len(md_files)}]: {file_path.name}")
                rule_data = self.parse_file(file_path)
                self.rules[file_path.name] = rule_data
            except (OSError, ValueError, SyntaxError) as e:
                logger.error(f"Error parsing {file_path}: {e}")
                # Add error entry
                self.rules[file_path.name] = {
                    "file": str(file_path.relative_to(self.law_dir.parent.parent.parent)),
                    "error": str(e),
                }

        # Create compiled structure
        compiled = {
            "metadata": {
                "compiler_version": "1.0.0",
                "source_directory": str(self.law_dir),
                "total_rules": len(self.rules),
                "successful_rules": len([r for r in self.rules.values() if "error" not in r]),
                "timestamp": datetime.now().isoformat(),
            },
            "rules": self.rules,
        }

        return compiled

    def save(self, compiled_data: dict[str, Any]) -> None:
        """Save compiled data to output file."""
        # Ensure output directory exists
        self.output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_file, "w", encoding="utf-8") as f:
            json.dump(compiled_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Rule matrix saved to {self.output_file}")

        # Also save evidence file if specified
        if self.evidence_file:
            self.evidence_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.evidence_file, "w", encoding="utf-8") as f:
                json.dump(compiled_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Evidence saved to {self.evidence_file}")

    def run(self) -> None:
        """Run full compilation pipeline."""
        logger.info("Starting rule matrix compilation...")
        compiled = self.compile()
        self.save(compiled)
        logger.info("Compilation complete.")


def main():
    """Command-line entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Compile L2-Law rules into rule matrix JSON.")
    parser.add_argument(
        "--output",
        "-o",
        default="rule_matrix.json",
        help="Output JSON file path (default: rule_matrix.json)",
    )
    parser.add_argument(
        "--evidence",
        "-e",
        default=".sisyphus/evidence/task-4-rule-matrix.json",
        help="Evidence file path for Sisyphus (default: .sisyphus/evidence/task-4-rule-matrix.json)",
    )
    parser.add_argument(
        "--law-dir",
        "-d",
        default="nucleus/Z-Core/L2-Law/rules",
        help="Path to L2-Law rules directory (default: nucleus/Z-Core/L2-Law/rules)",
    )

    args = parser.parse_args()

    # Resolve paths relative to project root
    root = Path(__file__).resolve().parent.parent.parent
    law_dir = root / args.law_dir
    output_file = root / args.output
    evidence_file = root / args.evidence

    # Create compiler and run
    compiler = RuleMatrixCompiler(law_dir, output_file, evidence_file)

    try:
        compiler.run()
        click.echo(f"Successfully compiled rule matrix to {output_file}")
        sys.exit(0)
    except (subprocess.SubprocessError, OSError) as e:
        logger.error(f"Compilation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
