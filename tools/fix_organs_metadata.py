#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Summary: Batch fix YAML metadata in organs documentation files
---

This script scans all .md files in organs/ and fixes missing YAML metadata fields.
"""

import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set

# Default values for different domains
DEFAULT_VALUES = {
    "D-Execution": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Execution 域文档定义任务执行规则，修改需要架构评审",
        "Tags": ["execution", "orchestration"],
    },
    "D-Economy": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Economy 域文档定义能量代谢规则，修改需要经济评审",
        "Tags": ["economy", "metabolism"],
    },
    "D-Memory": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Memory 域文档定义记忆管理规则，修改需要记忆评审",
        "Tags": ["memory", "storage"],
    },
    "D-Immunity": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Immunity 域文档定义安全防护规则，修改需要安全评审",
        "Tags": ["immunity", "security"],
    },
    "D-Genesis": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Genesis 域文档定义系统演化规则，修改需要演化评审",
        "Tags": ["genesis", "evolution"],
    },
    "D-Excretion": {
        "Type": "Knowledge",
        "Status": "ACTIVE",
        "Version": "1.0.0",
        "Owner": "@Prime",
        "Constraint": "[!!] Excretion 域文档定义清理归档规则，修改需要归档评审",
        "Tags": ["excretion", "archive"],
    },
}

# Type mappings based on file keywords
TYPE_MAPPINGS = {
    "README": "Knowledge",
    "ARCHITECTURE": "Knowledge",
    "MIGRATION": "Knowledge",
    "SECURITY": "Knowledge",
    "protocol": "Protocol",
    "standard": "Standard",
    "axiom": "Knowledge",
    "rules": "Knowledge",
}

# Tag mappings based on file keywords
TAG_MAPPINGS = {
    "symphony": ["symphony", "orchestration", "multi-agent"],
    "agent": ["agent", "orchestration"],
    "lifecycle": ["lifecycle", "agent"],
    "tool": ["tool", "invocation"],
    "protocol": ["protocol", "standard"],
    "standard": ["standard", "protocol"],
    "entropy": ["entropy", "hygiene"],
    "hygiene": ["hygiene", "entropy"],
    "creation": ["creation", "genesis", "protocol"],
    "semantic": ["semantic", "filesystem"],
    "filesystem": ["semantic", "filesystem"],
    "interface": ["interface", "standard"],
    "layering": ["layering", "architecture"],
    "physiological": ["physiological", "mapping"],
    "retention": ["retention", "trash", "policy"],
    "trash": ["retention", "trash", "policy"],
    "oblivion": ["oblivion", "axiom"],
    "meta-rules": ["meta", "rules"],
    "new_agents": ["agent", "creation", "genesis"],
}


def extract_yaml_block(content: str) -> Optional[Dict[str, str]]:
    """Extract YAML frontmatter block from content."""
    yaml_pattern = r'^---\n(.*?)\n---'
    match = re.search(yaml_pattern, content, re.DOTALL)
    if not match:
        return None

    yaml_text = match.group(1)
    metadata = {}
    for line in yaml_text.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            metadata[key.strip()] = value.strip()
    return metadata


def infer_domain_from_path(file_path: Path) -> Optional[str]:
    """Infer domain from file path."""
    path_str = str(file_path)
    if "D-Execution" in path_str:
        return "D-Execution"
    elif "D-Economy" in path_str:
        return "D-Economy"
    elif "D-Memory" in path_str:
        return "D-Memory"
    elif "D-Immunity" in path_str:
        return "D-Immunity"
    elif "D-Genesis" in path_str:
        return "D-Genesis"
    elif "D-Excretion" in path_str:
        return "D-Excretion"
    return None


def infer_type_from_filename(filename: str) -> str:
    """Infer Type from filename."""
    for keyword, type_val in TYPE_MAPPINGS.items():
        if keyword.lower() in filename.lower():
            return type_val
    return "Knowledge"


def infer_tags_from_filename(filename: str) -> Set[str]:
    """Infer Tags from filename."""
    tags = set()
    for keyword, tag_list in TAG_MAPPINGS.items():
        if keyword in filename.lower():
            tags.update(tag_list)
    return tags


def generate_summary(filename: str, domain: str, type_val: str) -> str:
    """Generate a reasonable summary based on filename."""
    # Extract meaningful name
    name = filename.replace('.md', '')
    # Remove prefixes
    for prefix in ['R3-ACT-GEN-', 'R2-HER-']:
        name = name.replace(prefix, '')
    # Replace underscores and hyphens with spaces
    name = name.replace('_', ' ').replace('-', ' ')

    domain_map = {
        "D-Execution": "执行域",
        "D-Economy": "能量域",
        "D-Memory": "记忆域",
        "D-Immunity": "免疫域",
        "D-Genesis": "演化域",
        "D-Excretion": "排泄域",
    }

    type_map = {
        "Knowledge": "知识文档",
        "Strategy": "战略文档",
        "Law": "法律规则",
        "Framework": "框架",
        "Protocol": "协议",
        "Standard": "标准",
    }

    return f"{domain_map.get(domain, '系统')} {type_map.get(type_val, '文档')}：{name}"


def fix_yaml_metadata(file_path: Path) -> bool:
    """Fix YAML metadata in a single file."""
    content = file_path.read_text(encoding='utf-8')

    # Extract existing YAML
    existing_metadata = extract_yaml_block(content)

    if existing_metadata is None:
        print(f"  ⚠️  No YAML block found in {file_path.name}, creating new one")
        existing_metadata = {}

    # Infer values
    domain = infer_domain_from_path(file_path)
    if not domain:
        print(f"  ⚠️  Cannot infer Domain for {file_path.name}")
        return False

    defaults = DEFAULT_VALUES[domain]
    type_val = existing_metadata.get('Type') or infer_type_from_filename(file_path.name)
    status = existing_metadata.get('Status') or defaults['Status']
    version = existing_metadata.get('Version') or defaults['Version']
    owner = existing_metadata.get('Owner') or defaults['Owner']
    layer = existing_metadata.get('Layer') or domain
    constraint = existing_metadata.get('Constraint') or defaults['Constraint']
    summary = existing_metadata.get('Summary')

    if not summary or '---' in summary:
        summary = generate_summary(file_path.name, domain, type_val)

    tags_str = existing_metadata.get('Tags', '')
    tags = infer_tags_from_filename(file_path.name)
    # Add default tags
    tags.update(defaults['Tags'])

    # Update YAML with missing fields
    updated = False
    updates = []

    if 'Type' not in existing_metadata:
        updated = True
        updates.append(f'Type: {type_val}')
    if 'Status' not in existing_metadata:
        updated = True
        updates.append(f'Status: {status}')
    if 'Version' not in existing_metadata:
        updated = True
        updates.append(f'Version: {version}')
    if 'Owner' not in existing_metadata:
        updated = True
        updates.append(f'Owner: {owner}')
    if 'Layer' not in existing_metadata:
        updated = True
        updates.append(f'Layer: {layer}')
    if 'Constraint' not in existing_metadata:
        updated = True
        updates.append(f'Constraint: {constraint}')
    if 'Summary' not in existing_metadata or '---' in existing_metadata.get('Summary', ''):
        updated = True
        updates.append(f'Summary: {summary}')
    if 'Tags' not in existing_metadata or not tags_str.strip():
        if tags:
            updated = True
            tags_formatted = '\n' + '\n'.join(f'- {tag}' for tag in sorted(tags))
            updates.append(f'Tags:{tags_formatted}')

    if not updated:
        return False

    # Rebuild YAML block
    yaml_lines = ['---']
    yaml_lines.append(f"Type: {existing_metadata.get('Type', type_val)}")
    yaml_lines.append(f"Status: {existing_metadata.get('Status', status)}")
    yaml_lines.append(f"Version: {existing_metadata.get('Version', version)}")
    yaml_lines.append(f"Owner: {existing_metadata.get('Owner', owner)}")
    yaml_lines.append(f"Layer: {existing_metadata.get('Layer', layer)}")
    yaml_lines.append(f"Constraint: {existing_metadata.get('Constraint', constraint)}")
    yaml_lines.append(f'Summary: {existing_metadata.get("Summary", summary)}')

    if 'Tags' in existing_metadata and existing_metadata['Tags'].strip():
        yaml_lines.append(f"Tags: {existing_metadata['Tags']}")
    elif tags:
        yaml_lines.append("Tags:")
        for tag in sorted(tags):
            yaml_lines.append(f"- {tag}")

    yaml_lines.append('---')

    # Replace or add YAML block
    if existing_metadata:
        new_content = re.sub(
            r'^---\n(.*?)\n---',
            '\n'.join(yaml_lines),
            content,
            count=1,
            flags=re.DOTALL
        )
    else:
        # Add YAML block at the beginning
        new_content = '\n'.join(yaml_lines) + '\n\n' + content

    file_path.write_text(new_content, encoding='utf-8')
    print(f"  ✅ Fixed {file_path.name}")
    for update in updates:
        print(f"      {update}")
    return True


def main():
    """Main function."""
    organs_path = Path("/Users/xiamingxing/SharedBrain/organs")

    if not organs_path.exists():
        print(f"❌ Path not found: {organs_path}")
        sys.exit(1)

    print(f"🔍 Scanning {organs_path}...")

    md_files = list(organs_path.rglob("*.md"))
    print(f"📊 Found {len(md_files)} .md files\n")

    fixed_count = 0
    for md_file in sorted(md_files):
        if fix_yaml_metadata(md_file):
            fixed_count += 1

    print(f"\n✨ Fixed {fixed_count} files")


if __name__ == "__main__":
    main()
