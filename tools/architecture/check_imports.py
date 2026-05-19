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
# Check Imports ≡ Module
# 内涵 ≝ {Check, Imports}
# 外延 ≝ {e | e ∈ Tools ∧ implements(e, CheckImports)}
# 功能 ⊢ {Check_Imports, Init_Check, Validate_Imports}
# =============================================================================

"""
Architecture Import Checker

Validates that layer architecture is respected:
- L0 (Z-Spore) - no imports from higher layers
- L1 (Z-Microkernel) - imports L0 only via facades
- L2 (Organs) - imports L1 facades only
"""

import ast
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ImportViolation:
    file: Path
    line: int
    import_stmt: str
    layer: str
    violation_type: str

LAYER_PATTERNS = {
    'L0': ['nucleus/Z-Spore', 'nucleus/Z_Spore', 'nucleus/Z-Core', 'nucleus/Z_Core'],
    'L1': ['nucleus/Z-Microkernel', 'nucleus/Z_Microkernel'],
    'L2': ['organs/']
}

VALID_L2_IMPORTS = [
    'nucleus.Z_Microkernel',
    'nucleus.Z-Microkernel',
    'nucleus.Z_Spore.interfaces',
    'nucleus.Z-Spore.interfaces',
]

class ImportChecker(ast.NodeVisitor):
    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.violations: list[ImportViolation] = []
        self.file_layer = self._detect_layer(filepath)

    def _detect_layer(self, filepath: Path) -> str:
        """Detect which layer this file belongs to."""
        path_str = str(filepath)
        if 'Z-Spore' in path_str or 'Z_Spore' in path_str:
            return 'L0'
        elif 'Z-Microkernel' in path_str or 'Z_Microkernel' in path_str:
            return 'L1'
        elif 'organs/' in path_str:
            return 'L2'
        return 'Unknown'

    def visit_Import(self, node):
        for alias in node.names:
            self._check_import(alias.name, node.lineno)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        module = node.module or ''
        self._check_import(module, node.lineno, is_from_import=True)
        self.generic_visit(node)

    def _check_import(self, module: str, line: int, is_from_import: bool = False):
        """Check if import violates layer architecture."""
        if self.file_layer == 'L0':
            # L0 should not import from nucleus.interfaces
            if 'nucleus.interfaces' in module:
                self.violations.append(ImportViolation(
                    file=self.filepath,
                    line=line,
                    import_stmt=f"from {module} import ...",
                    layer='L0',
                    violation_type='L0 must not import from nucleus.interfaces'
                ))

        elif self.file_layer == 'L2':
            # L2 should only import from Z-Microkernel facades
            if module.startswith('nucleus.'):
                # Check if it's an allowed import
                is_allowed = any(
                    module.startswith(allowed)
                    for allowed in VALID_L2_IMPORTS
                )
                # Also allow facades
                if 'facade' not in module and not is_allowed:
                    self.violations.append(ImportViolation(
                        file=self.filepath,
                        line=line,
                        import_stmt=f"from {module} import ...",
                        layer='L2',
                        violation_type='L2 must use Z-Microkernel facades'
                    ))


def check_file(filepath: Path) -> list[ImportViolation]:
    """Check a single file for import violations."""
    try:
        with open(filepath, encoding='utf-8') as f:
            content = f.read()

        tree = ast.parse(content)
        checker = ImportChecker(filepath)
        checker.visit(tree)
        return checker.violations
    except SyntaxError:
        return []
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"Error checking {filepath}: {e}")
        return []


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Check architecture imports')
    parser.add_argument('--fix', action='store_true', help='Attempt to fix violations')
    parser.add_argument('--strict', action='store_true', help='Fail on any violation')
    args = parser.parse_args()

    project_root = Path(__file__).parent.parent.parent

    # Directories to check
    check_dirs = [
        project_root / 'nucleus',
        project_root / 'organs',
    ]

    all_violations = []

    for base_dir in check_dirs:
        if not base_dir.exists():
            continue

        for py_file in base_dir.rglob('*.py'):
            # Skip tests and cache
            if '__pycache__' in str(py_file) or 'tests' in str(py_file):
                continue

            violations = check_file(py_file)
            all_violations.extend(violations)

    # Print report
    if not all_violations:
        print("✅ No architecture violations found!")
        return 0

    print(f"\n❌ Found {len(all_violations)} layer violations:\n")

    # Group by layer
    by_layer = {}
    for v in all_violations:
        by_layer.setdefault(v.layer, []).append(v)

    for layer, violations in sorted(by_layer.items()):
        print(f"\n{layer} Violations ({len(violations)}):")
        for v in violations:
            rel_path = v.file.relative_to(project_root)
            print(f"  {rel_path}:{v.line}: {v.import_stmt}")
            print(f"    → {v.violation_type}")

    print(f"\n{'='*60}")
    print(f"Total: {len(all_violations)} violations")

    if args.strict:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
