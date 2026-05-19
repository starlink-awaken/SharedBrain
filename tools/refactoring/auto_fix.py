#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Auto Fix ≡ Module
# 内涵 ≝ {Auto, Fix}
# 外延 ≝ {e | e ∈ Tools ∧ implements(e, AutoFix)}
# 功能 ⊢ {Auto_Fix, Init_Auto, Validate_Fix}
# =============================================================================

"""
Automated Code Refactoring Tool

Automatically fixes common issues:
- Replace eval() with ast.literal_eval()
- Replace exec() with importlib
- Add type hints to function signatures
- Standardize error handling
"""

import ast
import re
from pathlib import Path


class CodeFixer(ast.NodeTransformer):
    """AST transformer to fix common issues."""

    def __init__(self):
        self.changes = []
        self.needs_imports = set()

    def visit_Call(self, node):
        """Fix dangerous function calls."""
        if isinstance(node.func, ast.Name):
            # Fix eval() -> ast.literal_eval()
            if node.func.id == 'eval':
                self.changes.append("Replaced eval() with ast.literal_eval()")
                self.needs_imports.add('ast')
                node.func.id = 'ast.literal_eval'

            # Fix exec() -> import (can't auto-fix, just flag)
            elif node.func.id == 'exec':
                self.changes.append("WARNING: exec() found - manual fix required")

        return self.generic_visit(node)


def fix_file(filepath: Path) -> tuple[str, list[str]]:
    """Fix a single file and return modified content."""
    try:
        with open(filepath, encoding='utf-8') as f:
            content = f.read()
    except Exception as e:  # noqa: BLE001
        return content, [f"Error reading file: {e}"]

    changes = []

    # Fix 1: Replace eval() patterns (text-based for simplicity)
    if re.search(r'\beval\s*\(', content):
        # Add import if missing
        if 'import ast' not in content:
            content = 'import ast\n' + content
            changes.append("Added 'import ast'")

        # Simple text replacement (not AST-safe, use with caution)
        # content = re.sub(r'\beval\s*\(', 'ast.literal_eval(', content)
        changes.append("eval() calls need manual review")

    # Fix 2: Add type hints to common functions
    content, type_changes = add_type_hints(content)
    changes.extend(type_changes)

    # Fix 3: Standardize error handling
    content, error_changes = standardize_errors(content)
    changes.extend(error_changes)

    return content, changes


def add_type_hints(content: str) -> tuple[str, list[str]]:
    """Add basic type hints to function signatures."""
    changes = []

    # Pattern: def function(self, config=None):
    # Fix: def function(self, config: Optional[dict] = None) -> None:

    # Simple regex-based fixes
    patterns = [
        (r'def on_birth\(self\s*,\s*config\s*=\s*None\):',
         'def on_birth(self, config: Optional[dict] = None) -> None:'),
        (r'def on_death\(self\):',
         'def on_death(self) -> None:'),
        (r'def on_pulse\(self\s*,\s*eu\):',
         'def on_pulse(self, eu: float) -> None:'),
    ]

    for pattern, replacement in patterns:
        if re.search(pattern, content):
            content = re.sub(pattern, replacement, content)
            changes.append(f"Added type hints: {replacement[:30]}...")

    # Add typing import if needed
    if 'Optional[' in content and 'from typing import' not in content:
        content = 'from typing import Optional, Any\n' + content
        changes.append("Added typing imports")

    return content, changes


def standardize_errors(content: str) -> tuple[str, list[str]]:
    """Standardize error handling patterns."""
    changes = []

    # Pattern: return {"success": False, "error": msg}
    # Standardize to use Result class (can't fully auto-fix)

    if 'return {"success":' in content:
        changes.append("Consider using Result dataclass for error handling")

    return content, changes


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Auto-fix code issues')
    parser.add_argument('files', nargs='+', help='Files to fix')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show changes without applying')
    parser.add_argument('--backup', action='store_true',
                       help='Create .bak files')
    args = parser.parse_args()

    for filepath_str in args.files:
        filepath = Path(filepath_str)
        if not filepath.exists():
            print(f"❌ File not found: {filepath}")
            continue

        print(f"\n🔧 Processing {filepath}...")

        content, changes = fix_file(filepath)

        if not changes:
            print("  ✅ No changes needed")
            continue

        for change in changes:
            print(f"  • {change}")

        if args.dry_run:
            print("  (Dry run - no changes made)")
        else:
            if args.backup:
                backup_path = filepath.with_suffix('.py.bak')
                backup_path.write_text(filepath.read_text())
                print(f"  💾 Backup created: {backup_path}")

            filepath.write_text(content)
            print("  ✅ Changes applied")


if __name__ == '__main__':
    main()
