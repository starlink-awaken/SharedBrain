"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fix Metadata Comprehensive ≡ Module
# 内涵 ≝ {Fix, Metadata, Comprehensive}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, FixMetadataComprehensive)}
# 功能 ⊢ {Fix_Metadata, Metadata_Comprehensive, Comprehensive_Init}
# =============================================================================

"""
Comprehensive Metadata Fixer
============================

This script scans the project for Markdown (.md) and Python (.py) files
that are missing required YAML frontmatter (metadata).

It automatically injects a compliant header based on the file's location
within the 7-Chakra architecture.

Target Directories:
- docs/
- organs/
- nucleus/
- bin/

Inference Logic:
- Layer:
    - nucleus/Z-Core -> L0-L2
    - nucleus/Z-Spore -> L0
    - nucleus/Z-Microkernel -> L3
    - organs/ -> L3
    - docs/20-architecture -> L1
    - docs/50-reference -> L2
    - docs/ -> L4 (default)
- Type:
    - .py -> Organ / Component
    - .md -> Documentation / Standard / Rule

Usage:
    python bin/devtools/governance/fix_metadata_comprehensive.py
"""

import os
from pathlib import Path

import click

# Root of the repository
ROOT = Path(__file__).resolve().parent.parent.parent.parent

# Files to exclude
EXCLUDE_DIRS = {
    ".git",
    ".github",
    ".githooks",
    ".idea",
    ".vscode",
    "__pycache__",
    "node_modules",
    "venv",
    ".sisyphus",
    "output",
}

EXCLUDE_FILES = {
    "requirements.txt",
    ".gitignore",
    ".DS_Store",
}

# Protected paths (do not touch)
PROTECTED_PATHS = [
    "nucleus/Z-Spore/dna/",
    "nucleus/Z-Core/L0-Genome/",
]


def is_protected(path: Path) -> bool:
    posix_path = path.as_posix()
    for protected in PROTECTED_PATHS:
        if protected in posix_path:
            return True
    return False


def has_yaml_frontmatter(text: str, extension: str) -> bool:
    """Check if the text already has YAML frontmatter."""
    if extension == ".md":
        # Check for --- at the start
        return text.strip().startswith("---")
    elif extension == ".py":
        # Check for triple-quoted string with YAML
        # Simple heuristic: look for --- inside the first 2000 chars
        return "---" in text[:2000] and ("Type:" in text[:2000] or "type:" in text[:2000])
    return False


def infer_metadata(path: Path) -> dict:
    """Infer metadata based on file path."""
    posix_path = path.as_posix()

    # Defaults
    meta = {
        "Type": "Documentation",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Sisyphus",
        "Layer": "L4",
        "Constraint": "[!!] AUTO_ADDED_METADATA",
        "Summary": f"Auto-generated metadata for {path.name}",
        "Tags": ["auto-metadata"],
    }

    # Layer Inference
    if "nucleus/Z-Core" in posix_path:
        meta["Layer"] = "L0-L2"
        meta["Type"] = "Core"
    elif "nucleus/Z-Spore" in posix_path:
        meta["Layer"] = "L0"
        meta["Type"] = "Gene"
    elif "nucleus/Z-Microkernel" in posix_path:
        meta["Layer"] = "L3"
        meta["Type"] = "Kernel"
    elif "organs/" in posix_path:
        meta["Layer"] = "L3"
        meta["Type"] = "Organ"
    elif "docs/10-strategy" in posix_path:
        meta["Layer"] = "L1"
    elif "docs/20-architecture" in posix_path:
        meta["Layer"] = "L1"
    elif "docs/50-reference" in posix_path:
        meta["Layer"] = "L2"
    elif "docs/90-internal" in posix_path:
        meta["Layer"] = "L4"
        meta["Type"] = "Internal"

    # Type Inference adjustment
    if path.suffix == ".py":
        if meta["Type"] == "Documentation":
            meta["Type"] = "Component"
            if "bin/" in posix_path:
                meta["Type"] = "Tool"

    return meta


def generate_frontmatter(meta: dict, extension: str) -> str:
    """Generate the YAML block."""
    yaml_block = (
        "---\n"
        f"Type: {meta['Type']}\n"
        f"Status: {meta['Status']}\n"
        f"Version: {meta['Version']}\n"
        f"Owner: '{meta['Owner']}'\n"
        f"Layer: {meta['Layer']}\n"
        f"Constraint: '{meta['Constraint']}'\n"
        f"Summary: '{meta['Summary']}'\n"
        "Tags:\n"
    )
    for tag in meta["Tags"]:
        yaml_block += f"- {tag}\n"
    yaml_block += "---\n"

    if extension == ".py":
        return f'"""\n{yaml_block}"""\n\n'
    else:
        return f"{yaml_block}\n"


def process_file(path: Path) -> bool:
    """Process a single file. Returns True if modified."""
    if is_protected(path):
        # print(f"Skipping protected file: {path}")
        return False

    try:
        text = path.read_text(encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        click.echo(f"Error reading {path}: {e}")
        return False

    if has_yaml_frontmatter(text, path.suffix):
        return False

    click.echo(f"Fixing metadata for: {path}")
    meta = infer_metadata(path)
    header = generate_frontmatter(meta, path.suffix)

    if path.suffix == ".py":
        # Preserve shebang
        if text.startswith("#!"):
            lines = text.splitlines(True)
            new_text = lines[0] + header + "".join(lines[1:])
        else:
            new_text = header + text
    else:
        new_text = header + text

    try:
        path.write_text(new_text, encoding="utf-8")
        return True
    except Exception as e:  # noqa: BLE001
        click.echo(f"Error writing {path}: {e}")
        return False


def main():
    click.echo(f"Scanning root: {ROOT}")
    modified_count = 0

    targets = [ROOT / "docs", ROOT / "organs", ROOT / "nucleus", ROOT / "bin"]

    for target_dir in targets:
        if not target_dir.exists():
            continue

        for root, dirs, files in os.walk(target_dir):
            # Exclude directories
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            for file in files:
                if file in EXCLUDE_FILES:
                    continue

                path = Path(root) / file
                if path.suffix not in [".md", ".py"]:
                    continue

                if process_file(path):
                    modified_count += 1

    click.echo(f"\nTotal files modified: {modified_count}")


if __name__ == "__main__":
    main()
