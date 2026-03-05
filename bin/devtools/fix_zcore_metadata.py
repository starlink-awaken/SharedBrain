#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Summary: Batch fix YAML metadata in Z-Core documentation files
---

This script scans all .md files in Z-Core and fixes missing YAML metadata fields.
"""

import os
import re
import sys
from pathlib import Path

# Default values for different contexts
DEFAULT_VALUES = {
    "L0-Genome": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Constraint": "[!!] Genome 层文档定义系统基本假设，修改需要架构评审",
    },
    "L1-Intent": {
        "Type": "Strategy",
        "Status": "ACTIVE",
        "Constraint": "[!!] Intent 层文档定义系统愿景和路线图，修改需要战略评审",
    },
    "L2-Law": {
        "Type": "Law",
        "Status": "ACTIVE",
        "Constraint": "[!!] Law 层文档定义系统行为规则，修改需要法律修订流程",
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

# Tag mappings based on file name
TAG_MAPPINGS = {
    "axiom": ["axiom", "principle"],
    "protocol": ["protocol", "standard"],
    "constitution": ["constitution", "governance"],
    "ethics": ["ethics", "morality"],
    "genesis": ["genesis", "creation"],
    "metabolism": ["metabolism", "economy"],
    "authority": ["authority", "governance"],
    "security": ["security", "protection"],
    "cognitive": ["cognitive", "intelligence"],
}


def extract_yaml_block(content: str) -> dict[str, str] | None:
    """Extract YAML frontmatter block from content."""
    yaml_pattern = r"^---\n(.*?)\n---"
    match = re.search(yaml_pattern, content, re.DOTALL)
    if not match:
        return None

    yaml_text = match.group(1)
    metadata = {}
    for line in yaml_text.split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata


def infer_layer_from_path(file_path: Path) -> str | None:
    """Infer Layer from file path."""
    if "L0-Genome" in str(file_path):
        return "L0-Genome"
    elif "L1-Intent" in str(file_path):
        return "L1-Intent"
    elif "L2-Law" in str(file_path):
        return "L2-Law"
    return None


def normalize_layer(layer: str | None) -> str:
    """Normalize layer value to full name."""
    if not layer:
        return "L0-Genome"  # Default
    layer_map = {
        "L0": "L0-Genome",
        "L1": "L1-Intent",
        "L2": "L2-Law",
        "L0-Genome": "L0-Genome",
        "L1-Intent": "L1-Intent",
        "L2-Law": "L2-Law",
    }
    # Handle combined layers like "L0-L2" - default to highest level
    if "-" in layer and layer not in layer_map:
        # Extract the last part (highest level)
        parts = layer.split("-")
        if parts[-1] in ["Genome", "Intent", "Law"]:
            return f"L{len(parts) - 1}-{parts[-1]}"
        # If it's something like "L0-L2", default to L2-Law
        return "L2-Law"
    return layer_map.get(layer, layer)


def infer_type_from_filename(filename: str) -> str:
    """Infer Type from filename."""
    for prefix, type_val in TYPE_MAPPINGS.items():
        if prefix in filename:
            return type_val
    return "Knowledge"


def infer_tags_from_filename(filename: str, layer: str | None = None) -> set[str]:
    """Infer Tags from filename."""
    tags = set()
    for keyword, tag_list in TAG_MAPPINGS.items():
        if keyword in filename.lower():
            tags.update(tag_list)

    # If no tags found, add default based on layer
    if not tags and layer:
        layer_tags = {
            "L0-Genome": ["genome", "ontology"],
            "L1-Intent": ["intent", "strategy", "vision"],
            "L2-Law": ["law", "rule", "governance"],
        }
        tags.update(layer_tags.get(layer, ["documentation"]))

    return tags


def generate_summary(filename: str, layer: str, type_val: str) -> str:
    """Generate a reasonable summary based on filename."""
    # Extract meaningful name
    name = filename.replace(".md", "")
    # Remove prefixes
    for prefix in ["R0-ACT-SYS-", "R1-ACT-SYS-", "R2-ACT-SYS-", "R2-HER-"]:
        name = name.replace(prefix, "")
    # Replace underscores and hyphens with spaces
    name = name.replace("_", " ").replace("-", " ")

    layer_map = {
        "L0-Genome": "基因组",
        "L1-Intent": "意图",
        "L2-Law": "法律",
    }

    type_map = {
        "Knowledge": "知识文档",
        "Strategy": "战略文档",
        "Law": "法律规则",
        "Framework": "框架",
    }

    return f"{layer_map.get(layer, '系统')} {type_map.get(type_val, '文档')}：{name}"


def fix_yaml_metadata(file_path: Path) -> bool:
    """Fix YAML metadata in a single file."""
    content = file_path.read_text(encoding="utf-8")

    # Extract existing YAML
    existing_metadata = extract_yaml_block(content)

    if existing_metadata is None:
        print(f"  ⚠️  No YAML block found in {file_path.name}")
        return False

    # Infer values
    layer_raw = existing_metadata.get("Layer") or infer_layer_from_path(file_path)
    if not layer_raw:
        print(f"  ⚠️  Cannot infer Layer for {file_path.name}")
        return False

    layer = normalize_layer(layer_raw)
    type_val = existing_metadata.get("Type") or infer_type_from_filename(file_path.name)
    status = existing_metadata.get("Status") or DEFAULT_VALUES[layer]["Status"]
    constraint = existing_metadata.get("Constraint") or DEFAULT_VALUES[layer]["Constraint"]
    summary = existing_metadata.get("Summary")

    if not summary or "---" in summary:
        summary = generate_summary(file_path.name, layer, type_val)

    tags_str = existing_metadata.get("Tags", "")
    tags = infer_tags_from_filename(file_path.name, layer)

    # Update YAML with missing fields
    updated = False
    updates = []

    if "Type" not in existing_metadata:
        updated = True
        updates.append(f"Type: {type_val}")
    if "Status" not in existing_metadata:
        updated = True
        updates.append(f"Status: {status}")
    if "Layer" not in existing_metadata:
        updated = True
        updates.append(f"Layer: {layer}")
    if "Constraint" not in existing_metadata:
        updated = True
        updates.append(f"Constraint: {constraint}")
    if "Summary" not in existing_metadata or "---" in existing_metadata.get("Summary", ""):
        updated = True
        updates.append(f"Summary: {summary}")
    if "Tags" not in existing_metadata or not tags_str.strip():
        if tags:
            updated = True
            tags_formatted = "\n" + "\n".join(f"- {tag}" for tag in sorted(tags))
            updates.append(f"Tags:{tags_formatted}")

    if not updated:
        return False

    # Rebuild YAML block
    yaml_lines = ["---"]
    yaml_lines.append(f"Type: {existing_metadata.get('Type', type_val)}")
    yaml_lines.append(f"Status: {existing_metadata.get('Status', status)}")

    if "Version" in existing_metadata:
        yaml_lines.append(f"Version: {existing_metadata['Version']}")
    elif "Version" not in existing_metadata:
        yaml_lines.append("Version: 1.0.0")

    yaml_lines.append(f"Owner: {existing_metadata.get('Owner', '@Prime')}")
    yaml_lines.append(f"Layer: {existing_metadata.get('Layer', layer)}")

    if "Constraint" in existing_metadata:
        yaml_lines.append(f"Constraint: {existing_metadata['Constraint']}")
    else:
        yaml_lines.append(f"Constraint: {constraint}")

    if "Summary" in existing_metadata and "---" not in existing_metadata["Summary"]:
        yaml_lines.append(f"Summary: {existing_metadata['Summary']}")
    else:
        yaml_lines.append(f"Summary: {summary}")

    if "Tags" in existing_metadata and existing_metadata["Tags"].strip():
        yaml_lines.append(f"Tags: {existing_metadata['Tags']}")
    elif tags:
        yaml_lines.append("Tags:")
        for tag in sorted(tags):
            yaml_lines.append(f"- {tag}")

    yaml_lines.append("---")

    # Replace YAML block
    new_content = re.sub(
        r"^---\n(.*?)\n---", "\n".join(yaml_lines), content, count=1, flags=re.DOTALL
    )

    file_path.write_text(new_content, encoding="utf-8")
    print(f"  ✅ Fixed {file_path.name}")
    for update in updates:
        print(f"      {update}")
    return True


def main():
    """Main function."""
    zcore_path = Path(os.environ.get("BOS_ROOT", os.getcwd())) / "nucleus/Z-Core"

    if not zcore_path.exists():
        print(f"❌ Path not found: {zcore_path}")
        sys.exit(1)

    print(f"🔍 Scanning {zcore_path}...")

    md_files = list(zcore_path.rglob("*.md"))
    print(f"📊 Found {len(md_files)} .md files\n")

    fixed_count = 0
    for md_file in sorted(md_files):
        if fix_yaml_metadata(md_file):
            fixed_count += 1

    print(f"\n✨ Fixed {fixed_count} files")


if __name__ == "__main__":
    main()
