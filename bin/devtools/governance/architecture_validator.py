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
# Architecture Validator ≡ Validator
# 内涵 ≝ {Architecture, Validator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ArchitectureValidator)}
# 功能 ⊢ {Architecture_Validator, Init_Architecture, Validate_Validator}
# =============================================================================

"""
---
Type: Tool
Status: Active
Layer: Governance
Summary: Architecture compliance validator CLI for SharedBrain B-OS
---

Architecture Compliance Validator

Validates project structure against Microkernel Fractal Axioms and
governance rules using the D-Immunity static analysis module.

Usage:
    python3 bin/devtools/governance/architecture_validator.py
    python3 bin/devtools/governance/architecture_validator.py --report
    python3 bin/devtools/governance/architecture_validator.py --json output.json
    python3 bin/devtools/governance/architecture_validator.py --file path/to/file.py
"""

import argparse
import json
import logging
import sys
from pathlib import Path

import click

# Import D-Immunity components
from organs.D_Immunity.organs.static import (
    ArchitectureValidator,
)

_log = logging.getLogger(__name__)

def print_report(result, detailed: bool = False):
    """Print compliance report to console.

    Args:
        result: ValidationResult from ArchitectureValidator
        detailed: Whether to print detailed violation information
    """
    click.echo("\n" + "=" * 80)
    click.echo("ARCHITECTURE COMPLIANCE REPORT")
    click.echo("=" * 80)
    click.echo(f"\nCompliance: {result.metrics.overall_compliance:.1%}")
    click.echo(f"Total Violations: {result.metrics.total_violations}")
    click.echo(f"Files Scanned: {result.metrics.total_files_scanned}")
    click.echo(f"Execution Time: {result.execution_time:.2f}s")
    click.echo(f"Trend: {result.metrics.trend_direction.title()}")

    if not result.violations:
        click.echo("\n✅ No violations found! Architecture is compliant.")
        return

    # Group by threat level
    by_threat_level = {}
    for v in result.violations:
        by_threat_level.setdefault(v.threat_level, []).append(v)

    # Print summary by threat level
    click.echo("\nViolations by Threat Level:")
    click.echo("-" * 80)
    for tl in range(5, 0, -1):
        count = result.metrics.violations_by_severity.get(tl, 0)
        if count > 0:
            click.echo(f"  TL{tl}: {count} violations")

    if detailed:
        # Print detailed violations
        for tl in range(5, 0, -1):
            violations = by_threat_level.get(tl, [])
            if not violations:
                continue

            click.echo(f"\nTHREAT LEVEL {tl} ({len(violations)}):")
            click.echo("-" * 80)

            for v in violations:
                click.echo(f"\n  ID: {v.violation_id}")
                click.echo(f"  Type: {v.violation_type}")
                click.echo(f"  Category: {v.category}")
                click.echo(f"  File: {v.file_path}")
                click.echo(f"  Description: {v.description}")
                if v.justification:
                    click.echo(f"  Justification: {v.justification}")
                if v.fix_instructions:
                    click.echo(f"  Fix: {v.fix_instructions}")

    click.echo("\n" + "=" * 80)

def export_json(result, output_path: Path):
    """Export report as JSON.

    Args:
        result: ValidationResult from ArchitectureValidator
        output_path: Path to write JSON file
    """
    data = {
        "compliance_percentage": result.metrics.overall_compliance,
        "total_violations": result.metrics.total_violations,
        "total_files_scanned": result.metrics.total_files_scanned,
        "execution_time": result.execution_time,
        "trend": result.metrics.trend_direction,
        "violations_by_severity": result.metrics.violations_by_severity,
        "compliance_by_category": result.metrics.compliance_by_category,
        "violations": [
            {
                "id": v.violation_id,
                "type": v.violation_type,
                "threat_level": v.threat_level,
                "category": v.category,
                "file_path": str(v.file_path),
                "description": v.description,
                "justification": v.justification,
                "fix_instructions": v.fix_instructions,
                "timestamp": v.timestamp,
            }
            for v in result.violations
        ],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, indent=2))
    _log.info(f"Report exported to {output_path}")

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Architecture compliance validator using D-Immunity"
    )
    parser.add_argument(
        "--file",
        help="Validate specific file instead of entire project",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate detailed report with all violations",
    )
    parser.add_argument(
        "--json",
        help="Export report as JSON to specified path",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output with debug logging",
    )

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="[%(levelname)s] %(message)s",
    )

    # Find project root (3 levels up from bin/devtools/governance/)
    root = Path(__file__).parent.parent.parent

    # Initialize validator
    _log.info("Initializing ArchitectureValidator...")
    validator = ArchitectureValidator(root_path=root, immunity_guard=None)

    # Run validation
    if args.file:
        # Validate single file
        file_path = Path(args.file)
        if not file_path.exists():
            _log.error(f"File not found: {file_path}")
            sys.exit(1)

        _log.info(f"Validating file: {file_path}")
        violations = validator.validate_file(file_path)

        # Create a minimal result for single file
        from organs.D_Immunity.organs.static.architecture_validator import (
            ComplianceMetrics,
            ValidationResult,
        )

        metrics = ComplianceMetrics(
            timestamp=0,
            overall_compliance=1.0 if len(violations) == 0 else 0.0,
            compliance_by_category={},
            violations_by_severity={v.threat_level: 1 for v in violations},
            total_files_scanned=1,
            total_violations=len(violations),
            trend_direction="stable",
        )

        result = ValidationResult(
            success=len(violations) == 0,
            violations=violations,
            metrics=metrics,
            execution_time=0.0,
            files_scanned=1,
        )
    else:
        # Validate entire project
        _log.info("Running full project validation...")
        result = validator.validate_all()

    # Print report
    if args.report or args.verbose:
        print_report(result, detailed=True)
    else:
        print_report(result, detailed=False)

    # Export JSON
    if args.json:
        export_json(result, Path(args.json))

    # Exit with error if critical violations (TL4 or TL5)
    critical_violations = [
        v for v in result.violations if v.threat_level >= 4
    ]
    if critical_violations:
        _log.error(
            f"Found {len(critical_violations)} critical violations (TL4+)"
        )
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
