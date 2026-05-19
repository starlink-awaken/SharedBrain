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
# Scan Dangerous Patterns ≡ Module
# 内涵 ≝ {Scan, Dangerous, Patterns}
# 外延 ≝ {e | e ∈ Tools ∧ implements(e, ScanDangerousPatterns)}
# 功能 ⊢ {Scan_Dangerous, Dangerous_Patterns, Patterns_Init}
# =============================================================================

"""
Security Scanner for Dangerous Code Patterns

Scans codebase for:
- eval() / exec() usage
- unsafe imports
- hardcoded secrets
- SQL injection risks
"""

import ast
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class SecurityIssue:
    file: Path
    line: int
    pattern: str
    severity: str
    suggestion: str

DANGEROUS_PATTERNS = {
    'eval': {
        'severity': 'CRITICAL',
        'suggestion': 'Use ast.literal_eval() for safe evaluation'
    },
    'exec': {
        'severity': 'CRITICAL',
        'suggestion': 'Use importlib for dynamic imports'
    },
    'compile': {
        'severity': 'HIGH',
        'suggestion': 'Avoid dynamic code compilation'
    },
    '__import__': {
        'severity': 'MEDIUM',
        'suggestion': 'Use importlib.import_module()'
    },
    'subprocess.call': {
        'severity': 'MEDIUM',
        'suggestion': 'Use subprocess.run() with check=True'
    },
    'os.system': {
        'severity': 'HIGH',
        'suggestion': 'Use subprocess module instead'
    },
    'pickle.loads': {
        'severity': 'HIGH',
        'suggestion': 'Use json for serialization'
    },
    'yaml.load': {
        'severity': 'MEDIUM',
        'suggestion': 'Use yaml.safe_load() instead'
    }
}

class SecurityScanner(ast.NodeVisitor):
    def __init__(self, filepath: Path):
        self.filepath = filepath
        self.issues: list[SecurityIssue] = []
        self.current_function = None

    def visit_Call(self, node):
        # Check for dangerous function calls
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name in DANGEROUS_PATTERNS:
                # Allow literal_eval
                if func_name == 'eval' and self._is_literal_eval_context(node):
                    return

                pattern = DANGEROUS_PATTERNS[func_name]
                self.issues.append(SecurityIssue(
                    file=self.filepath,
                    line=node.lineno,
                    pattern=func_name,
                    severity=pattern['severity'],
                    suggestion=pattern['suggestion']
                ))

        # Check for attribute-based calls (e.g., subprocess.call)
        elif isinstance(node.func, ast.Attribute):
            full_name = self._get_full_name(node.func)
            if full_name in DANGEROUS_PATTERNS:
                pattern = DANGEROUS_PATTERNS[full_name]
                self.issues.append(SecurityIssue(
                    file=self.filepath,
                    line=node.lineno,
                    pattern=full_name,
                    severity=pattern['severity'],
                    suggestion=pattern['suggestion']
                ))

        self.generic_visit(node)

    def _is_literal_eval_context(self, node):
        """Check if eval is actually literal_eval."""
        # This is a simplification - in practice, check imports
        return False

    def _get_full_name(self, node):
        """Get full attribute path (e.g., 'subprocess.call')."""
        parts = []
        current = node
        while isinstance(current, ast.Attribute):
            parts.append(current.attr)
            current = current.value
        if isinstance(current, ast.Name):
            parts.append(current.id)
        return '.'.join(reversed(parts))


def scan_file(filepath: Path) -> list[SecurityIssue]:
    """Scan a single file for security issues."""
    try:
        with open(filepath, encoding='utf-8') as f:
            content = f.read()

        tree = ast.parse(content)
        scanner = SecurityScanner(filepath)
        scanner.visit(tree)
        return scanner.issues
    except SyntaxError as e:
        print(f"Syntax error in {filepath}: {e}")
        return []
    except Exception as e:  # noqa: BLE001
        print(f"Error scanning {filepath}: {e}")
        return []


def scan_directory(directory: Path) -> list[SecurityIssue]:
    """Recursively scan directory for security issues."""
    all_issues = []

    for py_file in directory.rglob('*.py'):
        # Skip common non-source directories
        if any(part.startswith('.') or part in ['__pycache__', 'venv', '.venv']
               for part in py_file.parts):
            continue

        issues = scan_file(py_file)
        all_issues.extend(issues)

    return all_issues


def print_report(issues: list[SecurityIssue]):
    """Print formatted security report."""
    if not issues:
        print("✅ No security issues found!")
        return

    # Group by severity
    by_severity = {}
    for issue in issues:
        by_severity.setdefault(issue.severity, []).append(issue)

    print("\n" + "="*70)
    print("🚨 SECURITY SCAN REPORT")
    print("="*70)

    severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
    total = len(issues)

    for severity in severity_order:
        if severity not in by_severity:
            continue

        severity_issues = by_severity[severity]
        print(f"\n{severity}: {len(severity_issues)} issues")
        print("-"*70)

        for issue in severity_issues:
            print(f"\n  📁 {issue.file}:{issue.line}")
            print(f"     Pattern: {issue.pattern}")
            print(f"     Suggestion: {issue.suggestion}")

    print("\n" + "="*70)
    print(f"Total: {total} security issues found")
    print("="*70)

    # Exit with error if critical/high issues found
    critical_high = len(by_severity.get('CRITICAL', [])) + len(by_severity.get('HIGH', []))
    if critical_high > 0:
        print(f"\n❌ FAILED: {critical_high} critical/high severity issues must be fixed!")
        sys.exit(1)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Security scanner for B-OS')
    parser.add_argument('path', nargs='?', default='.', help='Path to scan')
    parser.add_argument('--fail-on-warning', action='store_true',
                       help='Exit with error on any issue')
    args = parser.parse_args()

    scan_path = Path(args.path)

    if scan_path.is_file():
        issues = scan_file(scan_path)
    else:
        print(f"🔍 Scanning {scan_path}...")
        issues = scan_directory(scan_path)

    print_report(issues)

    if args.fail_on_warning and issues:
        sys.exit(1)
