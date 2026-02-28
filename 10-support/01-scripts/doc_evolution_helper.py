#!/usr/bin/env python3
"""
Documentation Evolution Helper for SharedBrain.

This script helps manage document lifecycle: create, update, review, archive.
"""

import argparse
import re
from datetime import datetime
from pathlib import Path

# Document templates
FRONTMATTER_TEMPLATE = """---
Type: {doc_type}
Status: {status}
Version: '{version}'
Owner: '{owner}'
Authority: {authority}
Created: '{created}'
Layer: {layer}
---
"""

PROTOCOL_TEMPLATE = """---
Type: Protocol
Status: DRAFT
Version: '1.0.0'
Owner: '@Worker-Name'
Authority: 04-governance/INDEX.md
Created: '{date}'
Layer: L2
---

# {title}

## 目的

[描述协议的目的和目标]

---

## 核心流程

### 步骤 1: [名称]
**触发条件**: [描述]

**执行步骤**:
1. 步骤 1
2. 步骤 2

**输出**: [描述]

---

## 相关文档

- [相关文档 1](./related-doc.md)

---

_"[协议的核心理念]"_
"""

STANDARD_TEMPLATE = """---
Type: Standard
Status: DRAFT
Version: '1.0.0'
Owner: '@Worker-Name'
Authority: 04-governance/INDEX.md
Created: '{date}'
Layer: L2
---

# {title}

## 目的

[描述标准的目的和范围]

---

## 标准定义

### 规则 1: [名称]
**描述**: [详细描述]

**示例**:
```
[示例代码或内容]
```

**验证**: [如何验证]

---

## 相关文档

- [相关文档 1](./related-doc.md)

---

_"[标准的核心理念]"_
"""

KNOWLEDGE_TEMPLATE = """---
Type: Knowledge
Status: ACTIVE
Version: '1.0.0'
Owner: '@Worker-Name'
Authority: 07-memory/INDEX.md
Created: '{date}'
Layer: L4
---

# {title}

## 概述

[知识的概述和背景]

---

## 核心内容

### 主题 1
[内容]

### 主题 2
[内容]

---

## 示例

```
[示例]
```

---

## 相关资源

- [资源 1](./resource.md)

---

_"[知识的核心要点]"_
"""


class DocEvolutionHelper:
    """Helper for document lifecycle management."""

    def __init__(self):
        self.templates = {
            'protocol': PROTOCOL_TEMPLATE,
            'standard': STANDARD_TEMPLATE,
            'knowledge': KNOWLEDGE_TEMPLATE,
        }

    def create_document(
        self,
        doc_type: str,
        title: str,
        output_path: str | None = None
    ) -> Path:
        """Create a new document from template."""
        # Get template
        template = self.templates.get(doc_type)
        if not template:
            raise ValueError(f"Unknown document type: {doc_type}")

        # Generate content
        content = template.format(
            date=datetime.now().strftime('%Y-%m-%d'),
            title=title
        )

        # Determine output path
        if output_path:
            file_path = Path(output_path)
        else:
            # Auto-generate path based on type
            filename = self._title_to_filename(title)
            if doc_type == 'protocol':
                file_path = Path(f"04-governance/02-protocols/{filename}.md")
            elif doc_type == 'standard':
                file_path = Path(f"04-governance/03-standards/{filename}.md")
            elif doc_type == 'knowledge':
                file_path = Path(f"07-memory/01-knowledge/{filename}.md")
            else:
                file_path = Path(f"{filename}.md")

        # Create directory if needed
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        file_path.write_text(content, encoding='utf-8')

        print(f"✅ Created: {file_path}")
        return file_path

    def update_version(
        self,
        file_path: Path,
        bump_type: str = 'patch'
    ) -> str:
        """Update document version."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = file_path.read_text(encoding='utf-8')

        # Extract current version
        version_match = re.search(r"Version: '(\d+)\.(\d+)\.(\d+)'", content)
        if not version_match:
            raise ValueError("Version not found in frontmatter")

        major, minor, patch = map(int, version_match.groups())

        # Bump version
        if bump_type == 'major':
            major += 1
            minor = 0
            patch = 0
        elif bump_type == 'minor':
            minor += 1
            patch = 0
        elif bump_type == 'patch':
            patch += 1
        else:
            raise ValueError(f"Unknown bump type: {bump_type}")

        new_version = f"{major}.{minor}.{patch}"

        # Update version in content
        content = re.sub(
            r"Version: '\d+\.\d+\.\d+'",
            f"Version: '{new_version}'",
            content
        )

        # Add/update Updated field
        today = datetime.now().strftime('%Y-%m-%d')
        if 'Updated:' in content:
            content = re.sub(
                r"Updated: '\d{4}-\d{2}-\d{2}'",
                f"Updated: '{today}'",
                content
            )
        else:
            # Add Updated field after Created
            content = re.sub(
                r"(Created: '\d{4}-\d{2}-\d{2}')",
                f"\\1\nUpdated: '{today}'",
                content
            )

        # Write back
        file_path.write_text(content, encoding='utf-8')

        print(f"✅ Updated version: {new_version}")
        return new_version

    def archive_document(
        self,
        file_path: Path,
        reason: str
    ) -> Path:
        """Archive a document."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = file_path.read_text(encoding='utf-8')

        # Update status to ARCHIVED
        content = re.sub(
            r"Status: \w+",
            "Status: ARCHIVED",
            content
        )

        # Add archive info
        today = datetime.now().strftime('%Y-%m-%d')
        archive_note = f"\n> **ARCHIVED**: {today} - {reason}\n"

        # Insert after frontmatter
        content = re.sub(
            r"(---\n\n)",
            f"\\1{archive_note}",
            content
        )

        # Create archive directory
        archive_dir = Path(f"09-output/02-archives/docs-{today}")
        archive_dir.mkdir(parents=True, exist_ok=True)

        # Move to archive
        archive_path = archive_dir / file_path.name
        archive_path.write_text(content, encoding='utf-8')

        print(f"✅ Archived: {file_path} → {archive_path}")
        print(f"   Reason: {reason}")

        return archive_path

    def review_document(
        self,
        file_path: Path
    ) -> dict[str, any]:
        """Review a document for quality."""
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        content = file_path.read_text(encoding='utf-8')
        lines = content.split('\n')

        issues = []
        warnings = []

        # Check frontmatter
        if not content.startswith('---'):
            issues.append("Missing frontmatter")
        else:
            # Check required fields
            required_fields = ['Type', 'Status', 'Version', 'Owner', 'Authority', 'Created', 'Layer']
            for field in required_fields:
                if f"{field}:" not in content[:500]:  # Check first 500 chars
                    issues.append(f"Missing required field: {field}")

        # Check structure
        if '# ' not in content:
            issues.append("Missing main title")

        # Check for TODO/FIXME
        if 'TODO' in content or 'FIXME' in content:
            warnings.append("Contains TODO/FIXME markers")

        # Check for placeholder text
        placeholders = ['[描述]', '[内容]', '[示例]', '@Worker-Name']
        for placeholder in placeholders:
            if placeholder in content:
                warnings.append(f"Contains placeholder: {placeholder}")

        # Check links
        broken_links = []
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        for match in re.finditer(link_pattern, content):
            link_text, link_url = match.groups()
            if link_url.startswith('./') or link_url.startswith('../'):
                # Check relative link
                link_path = file_path.parent / link_url
                if not link_path.exists():
                    broken_links.append(link_url)

        if broken_links:
            warnings.append(f"Broken links: {', '.join(broken_links)}")

        # Generate report
        report = {
            'file': str(file_path),
            'lines': len(lines),
            'issues': issues,
            'warnings': warnings,
            'status': 'PASS' if not issues else 'FAIL'
        }

        return report

    def _title_to_filename(self, title: str) -> str:
        """Convert title to filename."""
        # Remove special characters
        filename = re.sub(r'[^\w\s-]', '', title.lower())
        # Replace spaces with hyphens
        filename = re.sub(r'[-\s]+', '-', filename)
        return filename


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Documentation Evolution Helper"
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new document')
    create_parser.add_argument('--type', required=True, choices=['protocol', 'standard', 'knowledge'])
    create_parser.add_argument('--title', required=True, help='Document title')
    create_parser.add_argument('--output', help='Output path (optional)')

    # Update command
    update_parser = subparsers.add_parser('update', help='Update document version')
    update_parser.add_argument('--file', required=True, help='File path')
    update_parser.add_argument('--bump', choices=['major', 'minor', 'patch'], default='patch')

    # Archive command
    archive_parser = subparsers.add_parser('archive', help='Archive a document')
    archive_parser.add_argument('--file', required=True, help='File path')
    archive_parser.add_argument('--reason', required=True, help='Archive reason')

    # Review command
    review_parser = subparsers.add_parser('review', help='Review a document')
    review_parser.add_argument('--file', required=True, help='File path')

    args = parser.parse_args()

    helper = DocEvolutionHelper()

    try:
        if args.command == 'create':
            helper.create_document(args.type, args.title, args.output)

        elif args.command == 'update':
            helper.update_version(Path(args.file), args.bump)

        elif args.command == 'archive':
            helper.archive_document(Path(args.file), args.reason)

        elif args.command == 'review':
            report = helper.review_document(Path(args.file))
            print("\n" + "="*60)
            print(f"📄 Document Review: {report['file']}")
            print("="*60)
            print(f"Lines: {report['lines']}")
            print(f"Status: {report['status']}")

            if report['issues']:
                print("\n❌ Issues:")
                for issue in report['issues']:
                    print(f"   - {issue}")

            if report['warnings']:
                print("\n⚠️  Warnings:")
                for warning in report['warnings']:
                    print(f"   - {warning}")

            if not report['issues'] and not report['warnings']:
                print("\n✅ No issues found!")

        else:
            parser.print_help()

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
