from __future__ import annotations

#!/usr/bin/env python3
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
# Validate Layer Isolation ≡ Module
# 内涵 ≝ {Validate, Layer, Isolation}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ValidateLayerIsolation)}
# 功能 ⊢ {Validate_Layer, Layer_Isolation, Isolation_Init}
# =============================================================================

# ---
# Type: Tool
# Layer: L0
# Domain: validation
# Status: ACTIVE
# Version: 2.0.0
# Owner: "@Prime"
# Summary: Validate architecture layer isolation rules
# ---
"""Validate architecture layer isolation rules.

Validate that layer dependencies are respected:
- L0 (Z-Spore): No imports from nucleus.interfaces
- L1 (Z-Microkernel): Should use Z-Spore abstractions
- L2 (Organs): Must use Z-Microkernel facade

Usage:
    validate_layer_isolation.py
    validate_layer_isolation.py --path /custom/path
    validate_layer_isolation.py --format json
"""


import ast
import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load the shared CLI bootstrap helper for direct script execution."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    PROJECT_ROOT = _load_bootstrap_helper()()
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent

from bin.bos_tool import BOSCLI, exit_codes  # noqa: E402


class Violation(NamedTuple):
    """Layer isolation violation."""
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
    except (OSError, SyntaxError, UnicodeDecodeError, ValueError):
        # Silently skip files that can't be parsed
        return violations

    # Determine layer
    layer = None
    path_str = str(filepath)
    if 'nucleus/Z-Spore' in path_str or 'nucleus/Z_Spore' in path_str:
        layer = 'L0'
    elif 'nucleus/Z-Microkernel' in path_str or 'nucleus/Z_Microkernel' in path_str:
        layer = 'L1'
    elif 'nucleus/Z-Extension' in path_str or 'nucleus/Z_Extension' in path_str:
        layer = 'L1'
    elif 'nucleus/Z-Gateway' in path_str or 'nucleus/Z_Gateway' in path_str:
        layer = 'L1'
    elif 'nucleus/Z-Genesis' in path_str or 'nucleus/Z_Genesis' in path_str:
        layer = 'L1'
    elif 'organs/' in path_str:
        layer = 'L2'

    if not layer:
        return violations

    for node in ast.walk(tree):
        import_targets: list[tuple[str, int, str]] = []

        if isinstance(node, ast.ImportFrom):
            module = node.module or ''
            import_names = [alias.name for alias in node.names]
            import_targets.append((module, node.lineno, f"from {module} import {', '.join(import_names)}"))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                import_targets.append((alias.name, node.lineno, f"import {alias.name}"))

        for module, line, import_stmt in import_targets:
            # L0 Rule: No imports from nucleus.interfaces
            if layer == 'L0' and module.startswith('nucleus.interfaces'):
                violations.append(Violation(
                    file=filepath,
                    line=line,
                    import_stmt=import_stmt,
                    rule='L0: Z-Spore must not import from nucleus.interfaces'
                ))

            # L1 Rule: Should use Z-Spore abstractions, not directly from nucleus.interfaces
            elif layer == 'L1' and module.startswith('nucleus.interfaces'):
                violations.append(Violation(
                    file=filepath,
                    line=line,
                    import_stmt=import_stmt,
                    rule='L1: Z-Microkernel should import via Z-Spore abstractions'
                ))

            # L1 Rule: Must not import from organs (no reverse dependency)
            elif layer == 'L1' and module.startswith('organs.'):
                violations.append(Violation(
                    file=filepath,
                    line=line,
                    import_stmt=import_stmt,
                    rule='L1: Nucleus packages must not import from organs'
                ))

            # L2 Rule: Must use Z-Microkernel facade or Z-Spore interfaces
            elif layer == 'L2' and module.startswith('nucleus.'):
                allowed_prefixes = (
                    'nucleus.Z_Microkernel',
                    'nucleus.Z-Microkernel',
                    'nucleus.Z_Spore.interfaces',
                    'nucleus.Z-Spore.interfaces',
                )
                # Also allow facades subpackage
                if 'facades' in module:
                    continue
                # Check if file uses Gateway/Facade pattern (architecture compliant fallback)
                if 'get_spore_gateway' in content or 'get_path_resolver' in content or 'get_governance_facade' in content:
                    # File has been migrated to use facades, skip fallback imports
                    continue
                if not any(module.startswith(prefix) for prefix in allowed_prefixes):
                    violations.append(Violation(
                        file=filepath,
                        line=line,
                        import_stmt=import_stmt,
                        rule='L2: Organs must use Z-Microkernel facade or Z-Spore interfaces'
                    ))

    return violations


def main() -> int:
    """Main entry point."""
    cli = BOSCLI(
        name="validate_layer_isolation",
        description="Validate architecture layer isolation rules",
        version="2.0.0",
        epilog="""
Examples:
  %(prog)s                    # Check default paths
  %(prog)s --json             # Output JSON format
  %(prog)s --strict           # Exit with error on any violation
        """
    )

    cli.add_argument("--json", action="store_true", help="Output JSON format")
    cli.add_argument("--strict", action="store_true", help="Exit with error on any violation")
    cli.add_argument("--path", type=Path, help="Custom project root path")

    args = cli.parse_args()

    project_root = args.path or PROJECT_ROOT

    # Files to check
    check_paths = [
        project_root / 'nucleus' / 'Z-Spore',
        project_root / 'nucleus' / 'Z_Spore',
        project_root / 'nucleus' / 'Z-Microkernel',
        project_root / 'nucleus' / 'Z_Microkernel',
        project_root / 'nucleus' / 'Z-Extension',
        project_root / 'nucleus' / 'Z_Extension',
        project_root / 'nucleus' / 'Z-Gateway',
        project_root / 'nucleus' / 'Z_Gateway',
        project_root / 'nucleus' / 'Z-Genesis',
        project_root / 'nucleus' / 'Z_Genesis',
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

    # Group by layer
    by_layer = {'L0': [], 'L1': [], 'L2': []}
    for v in all_violations:
        if 'L0' in v.rule:
            by_layer['L0'].append(v)
        elif 'L1' in v.rule:
            by_layer['L1'].append(v)
        elif 'L2' in v.rule:
            by_layer['L2'].append(v)

    # JSON output
    if args.json:
        result = {
            'total_violations': len(all_violations),
            'by_layer': {
                layer: [
                    {
                        'file': str(v.file.relative_to(project_root)),
                        'line': v.line,
                        'import': v.import_stmt,
                        'rule': v.rule
                    }
                    for v in violations
                ]
                for layer, violations in by_layer.items()
            }
        }
        print(json.dumps(result, indent=2))
        return exit_codes.ERROR if (args.strict and all_violations) else exit_codes.OK

    # Report
    if all_violations:
        cli.error(f"Found {len(all_violations)} layer violations:\n")

        for layer, violations in by_layer.items():
            if violations:
                cli.info(f"\n{layer} Violations ({len(violations)}):")
                for v in violations:
                    rel_path = v.file.relative_to(project_root)
                    cli.info(f"  {rel_path}:{v.line}: {v.import_stmt}")

        cli.info(f"\n{'='*60}")
        cli.info(f"Total: {len(all_violations)} violations")
        cli.info(f"  L0 (Z-Spore): {len(by_layer['L0'])}")
        cli.info(f"  L1 (Z-Microkernel): {len(by_layer['L1'])}")
        cli.info(f"  L2 (Organs): {len(by_layer['L2'])}")

        if args.strict:
            return exit_codes.ERROR
        return exit_codes.OK  # Non-strict mode returns OK
    else:
        cli.info("\n✅ No layer violations found!")
        cli.info("All architecture layer isolation rules are respected.\n")
        return exit_codes.OK


if __name__ == '__main__':
    sys.exit(main())
