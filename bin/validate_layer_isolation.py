#!/usr/bin/env python3
"""
---
Type: Tool
Layer: L0
Domain: validation
Status: ACTIVE
Version: 1.0.0
Summary: Validate architecture layer isolation rules
---

Validate that layer dependencies are respected:
- L0 (Z-Spore): No imports from nucleus.interfaces
- L1 (Z-Microkernel): Should use Z-Spore abstractions
- L2 (Organs): Must use Z-Microkernel facade
"""

from __future__ import annotations

import ast
import logging
import sys
from pathlib import Path
from typing import NamedTuple

logging.basicConfig(level=logging.INFO)
_log = logging.getLogger(__name__)


class Violation(NamedTuple):
    file: Path
    line: int
    import_stmt: str
    rule: str


def check_file(filepath: Path) -> list[Violation]:
    """Check a Python file for layer violations."""
    violations = []
    
    try:
        content = filepath.read_text(encoding='utf-8')
        tree = ast.parse(content)
    except Exception as e:
        _log.warning(f"Could not parse {filepath}: {e}")
        return violations
    
    # Determine layer
    layer = None
    path_str = str(filepath)
    if 'nucleus/Z-Spore' in path_str or 'nucleus/Z_Spore' in path_str:
        layer = 'L0'
    elif 'nucleus/Z-Microkernel' in path_str or 'nucleus/Z_Microkernel' in path_str:
        layer = 'L1'
    elif 'organs/' in path_str:
        layer = 'L2'
    
    if not layer:
        return violations
    
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ''
            line = node.lineno
            
            # Get import statement text
            import_names = [alias.name for alias in node.names]
            import_stmt = f"from {module} import {', '.join(import_names)}"
            
            # L0 Rule: No imports from nucleus.interfaces
            if layer == 'L0' and module.startswith('nucleus.interfaces'):
                violations.append(Violation(
                    file=filepath,
                    line=line,
                    import_stmt=import_stmt,
                    rule='L0: Z-Spore must not import from nucleus.interfaces'
                ))
            
            # L1 Rule: Should use Z-Spore abstractions, not directly from nucleus.interfaces
            if layer == 'L1' and module.startswith('nucleus.interfaces'):
                violations.append(Violation(
                    file=filepath,
                    line=line,
                    import_stmt=import_stmt,
                    rule='L1: Z-Microkernel should import via Z-Spore abstractions'
                ))
            
            # L2 Rule: Must use Z-Microkernel facade or Z-Spore interfaces
            # Allow nucleus.Z_Microkernel.* and nucleus.Z_Spore.interfaces.*
            if layer == 'L2' and module.startswith('nucleus.'):
                allowed_prefixes = (
                    'nucleus.Z_Microkernel',
                    'nucleus.Z-Microkernel',
                    'nucleus.Z_Spore.interfaces',
                    'nucleus.Z-Spore.interfaces',
                )
                # Also allow facades subpackage
                if 'facades' in module:
                    continue
                if not any(module.startswith(prefix) for prefix in allowed_prefixes):
                    violations.append(Violation(
                        file=filepath,
                        line=line,
                        import_stmt=import_stmt,
                        rule='L2: Organs must use Z-Microkernel facade or Z-Spore interfaces'
                    ))
    
    return violations


def main():
    """Main entry point."""
    project_root = Path(__file__).parent.parent
    
    # Files to check
    check_paths = [
        project_root / 'nucleus' / 'Z-Spore',
        project_root / 'nucleus' / 'Z_Spore',
        project_root / 'nucleus' / 'Z-Microkernel',
        project_root / 'nucleus' / 'Z_Microkernel',
        project_root / 'organs',
    ]
    
    all_violations = []
    
    for base_path in check_paths:
        if not base_path.exists():
            continue
        
        for py_file in base_path.rglob('*.py'):
            # Skip __pycache__ and tests
            if '__pycache__' in str(py_file) or 'tests' in str(py_file):
                continue
            
            violations = check_file(py_file)
            all_violations.extend(violations)
    
    # Report
    if all_violations:
        print(f"\n❌ Found {len(all_violations)} layer violations:\n")
        
        # Group by layer
        by_layer = {'L0': [], 'L1': [], 'L2': []}
        for v in all_violations:
            if 'L0' in v.rule:
                by_layer['L0'].append(v)
            elif 'L1' in v.rule:
                by_layer['L1'].append(v)
            elif 'L2' in v.rule:
                by_layer['L2'].append(v)
        
        for layer, violations in by_layer.items():
            if violations:
                print(f"\n{layer} Violations ({len(violations)}):")
                for v in violations:
                    rel_path = v.file.relative_to(project_root)
                    print(f"  {rel_path}:{v.line}: {v.import_stmt}")
        
        print(f"\n{'='*60}")
        print(f"Total: {len(all_violations)} violations")
        print(f"  L0 (Z-Spore): {len(by_layer['L0'])}")
        print(f"  L1 (Z-Microkernel): {len(by_layer['L1'])}")
        print(f"  L2 (Organs): {len(by_layer['L2'])}")
        return 1
    else:
        print("\n✅ No layer violations found!")
        print("All architecture layer isolation rules are respected.\n")
        return 0


if __name__ == '__main__':
    sys.exit(main())
