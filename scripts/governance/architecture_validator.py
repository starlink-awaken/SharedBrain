#!/usr/bin/env python3
"""
---
Type: Tool
Status: Active
Layer: Governance
Summary: Architecture compliance validator for SharedBrain B-OS
---

Architecture Compliance Validator

Validates project structure against Microkernel Fractal Axioms and
governance rules. Generates compliance reports and identifies violations.

Usage:
    python3 scripts/governance/architecture_validator.py
    python3 scripts/governance/architecture_validator.py --report
    python3 scripts/governance/architecture_validator.py --component nucleus
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

_log = logging.getLogger(__name__)

# Allowed directories in Z-Microkernel
MICROKERNEL_CORE_DIRS = {
    "gateways",
    "infrastructure",
    "mesh",
    "orchestrator",
    "organs",
    "syscall",
    "utilities",
    "data",  # Allowed for runtime data
    "__pycache__",  # Python cache
}

# Allowed files in root directory
ROOT_ALLOWED_FILES = {
    # Configuration
    "pyproject.toml",
    ".gitignore",
    ".editorconfig",
    ".python-version",
    ".pre-commit-config.yaml",
    ".geminiignore",
    # Documentation
    "README.md",
    "AGENTS.md",
    "LICENSE",
    "ROADMAP.md",
    "PROJECT_OVERVIEW.md",
    "SOUL.md",
    "ARCHITECTURE_TODO.md",
    "ARCHITECTURE_CLEANUP_SUMMARY.md",
    "ARCHITECTURE_CONSOLIDATION_COMPLETE.md",
    "ARCHITECTURE_CONSOLIDATION_PLAN.md",
    "ARCHITECTURE_CONSOLIDATION_SUMMARY.md",
    "CONSOLIDATION_REPORT.md",
    "FINAL_CONSOLIDATION_SUMMARY.md",
    "IMPORT_FIX_SUMMARY.md",
    # Project metadata
    "version.json",
    "requirements.txt",
    # Entry points
    "bos_cli",
    # Temporary (should be cleaned)
    ".DS_Store",
    ".coverage",
    "bos_daemon.pid",
    "workers.pid",
    # Scripts (should move to scripts/)
    "mark_task_in_progress.py",
    "run_tasks.sh",
    "setup_longcat.sh",
}

# Allowed hidden directories in root
ROOT_ALLOWED_HIDDEN_DIRS = {
    ".git",
    ".github",
    ".githooks",
    ".kiro",
    ".venv",
    ".agent",
    ".claude",
    ".gemini",
    ".serena",
    ".sisyphus",
    ".omc",
    ".crush",
    ".runtime",
    # Cache directories
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".hypothesis",
    ".benchmarks",
    "__pycache__",
}


@dataclass
class Violation:
    """Architecture compliance violation."""
    
    severity: str  # critical, high, medium, low
    category: str
    path: str
    message: str
    fix: str = ""


@dataclass
class ComplianceReport:
    """Architecture compliance report."""
    
    violations: List[Violation] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    compliance_percentage: float = 0.0
    
    def add_violation(self, violation: Violation):
        """Add a violation to the report."""
        self.violations.append(violation)
    
    def calculate_compliance(self):
        """Calculate overall compliance percentage."""
        if not self.metrics:
            return
        
        total_checks = sum(self.metrics.values())
        violations_count = len(self.violations)
        
        if total_checks == 0:
            self.compliance_percentage = 100.0
        else:
            self.compliance_percentage = max(
                0.0, 
                ((total_checks - violations_count) / total_checks) * 100
            )


class ArchitectureValidator:
    """Validates architecture compliance."""
    
    def __init__(self, root_path: Path):
        self.root = root_path
        self.report = ComplianceReport()
    
    def validate_all(self) -> ComplianceReport:
        """Run all validation checks."""
        _log.info("Running architecture compliance validation...")
        
        self.validate_nucleus_purity()
        self.validate_microkernel_structure()
        self.validate_organs_organization()
        self.validate_test_centralization()
        self.validate_root_directory()
        self.validate_documentation_organization()
        
        self.report.calculate_compliance()
        return self.report
    
    def validate_nucleus_purity(self):
        """Validate R0-ACT-SYS-AX01: Nucleus Purity."""
        _log.info("Validating nucleus purity...")
        
        nucleus = self.root / "nucleus"
        if not nucleus.exists():
            return
        
        checks = 0
        
        # Check for organs in nucleus (except Z-Microkernel/organs)
        for item in nucleus.iterdir():
            if item.name.startswith("D-"):
                checks += 1
                self.report.add_violation(Violation(
                    severity="critical",
                    category="nucleus_purity",
                    path=str(item.relative_to(self.root)),
                    message=f"Domain organ '{item.name}' found in nucleus",
                    fix=f"mv {item} organs/{item.name}"
                ))
        
        # Check nucleus/organs (should not exist, only Z-Microkernel/organs)
        nucleus_organs = nucleus / "organs"
        if nucleus_organs.exists() and nucleus_organs.is_dir():
            checks += 1
            self.report.add_violation(Violation(
                severity="critical",
                category="nucleus_purity",
                path=str(nucleus_organs.relative_to(self.root)),
                message="nucleus/organs/ directory exists (should be organs/ at root)",
                fix="Move organs to root level: mv nucleus/organs/* organs/"
            ))
        
        self.report.metrics["nucleus_purity"] = max(checks, 1)
    
    def validate_microkernel_structure(self):
        """Validate R0-ACT-SYS-AX02: Microkernel Structure."""
        _log.info("Validating microkernel structure...")
        
        microkernel = self.root / "nucleus" / "Z-Microkernel"
        if not microkernel.exists():
            return
        
        checks = 0
        
        # Check for non-core directories
        for item in microkernel.iterdir():
            if not item.is_dir():
                continue
            
            if item.name not in MICROKERNEL_CORE_DIRS:
                checks += 1
                self.report.add_violation(Violation(
                    severity="high",
                    category="microkernel_structure",
                    path=str(item.relative_to(self.root)),
                    message=f"Non-core directory '{item.name}' in Z-Microkernel",
                    fix=f"Move to appropriate location or remove"
                ))
        
        self.report.metrics["microkernel_structure"] = max(checks, 1)
    
    def validate_organs_organization(self):
        """Validate R0-ACT-SYS-AX03: Organs Organization."""
        _log.info("Validating organs organization...")
        
        organs_dir = self.root / "organs"
        if not organs_dir.exists():
            return
        
        checks = 0
        
        # Check for nested organs/organs structure
        nested_organs = organs_dir / "organs"
        if nested_organs.exists():
            checks += 1
            self.report.add_violation(Violation(
                severity="critical",
                category="organs_organization",
                path=str(nested_organs.relative_to(self.root)),
                message="Nested organs/organs/ structure found",
                fix="Merge into parent: mv organs/organs/* organs/ && rmdir organs/organs"
            ))
        
        # Check organ naming convention
        for item in organs_dir.iterdir():
            if not item.is_dir():
                continue
            
            if not item.name.startswith("D-") and item.name not in ["__pycache__", "organs"]:
                checks += 1
                self.report.add_violation(Violation(
                    severity="medium",
                    category="organs_organization",
                    path=str(item.relative_to(self.root)),
                    message=f"Organ '{item.name}' doesn't follow D-* naming convention",
                    fix=f"Rename to D-{item.name} or move if not an organ"
                ))
        
        self.report.metrics["organs_organization"] = max(checks, 1)
    
    def validate_test_centralization(self):
        """Validate test centralization policy."""
        _log.info("Validating test centralization...")
        
        checks = 0
        
        # Check for co-located tests in organs
        organs_dir = self.root / "organs"
        if organs_dir.exists():
            for organ in organs_dir.glob("D-*/tests"):
                if organ.exists():
                    checks += 1
                    self.report.add_violation(Violation(
                        severity="critical",
                        category="test_centralization",
                        path=str(organ.relative_to(self.root)),
                        message=f"Co-located tests found in {organ.parent.name}",
                        fix=f"mv {organ}/*.py tests/unit/organs/{organ.parent.name}/ && rm -rf {organ}"
                    ))
        
        # Check for co-located tests in nucleus
        nucleus_dir = self.root / "nucleus"
        if nucleus_dir.exists():
            for test_dir in nucleus_dir.rglob("tests"):
                if test_dir.is_dir() and test_dir.name == "tests":
                    checks += 1
                    self.report.add_violation(Violation(
                        severity="critical",
                        category="test_centralization",
                        path=str(test_dir.relative_to(self.root)),
                        message=f"Co-located tests found in nucleus",
                        fix=f"Move to tests/unit/nucleus/"
                    ))
        
        self.report.metrics["test_centralization"] = max(checks, 1)
    
    def validate_root_directory(self):
        """Validate root directory cleanliness."""
        _log.info("Validating root directory...")
        
        checks = 0
        
        for item in self.root.iterdir():
            # Skip allowed hidden directories
            if item.name.startswith(".") and item.is_dir():
                if item.name not in ROOT_ALLOWED_HIDDEN_DIRS:
                    checks += 1
                    self.report.add_violation(Violation(
                        severity="medium",
                        category="root_directory",
                        path=item.name,
                        message=f"Unexpected hidden directory: {item.name}",
                        fix="Review and move to appropriate location or add to allowed list"
                    ))
                continue
            
            # Skip allowed directories
            if item.is_dir() and item.name in ["nucleus", "organs", "tests", "docs", "demos", "scripts", "bin", "conductor", "requirements"]:
                continue
            
            # Check files
            if item.is_file() and item.name not in ROOT_ALLOWED_FILES:
                checks += 1
                severity = "high" if item.suffix == ".py" else "medium"
                self.report.add_violation(Violation(
                    severity=severity,
                    category="root_directory",
                    path=item.name,
                    message=f"Unexpected file in root: {item.name}",
                    fix=f"Move to appropriate directory (scripts/, docs/, etc.)"
                ))
        
        self.report.metrics["root_directory"] = max(checks, 1)
    
    def validate_documentation_organization(self):
        """Validate documentation organization."""
        _log.info("Validating documentation organization...")
        
        checks = 0
        
        # Check for markdown files in wrong locations
        for md_file in self.root.rglob("*.md"):
            # Skip allowed locations
            if any(parent.name in ["docs", ".github", ".kiro", "tests"] for parent in md_file.parents):
                continue
            
            # Skip root-level allowed docs
            if md_file.parent == self.root and md_file.name in ROOT_ALLOWED_FILES:
                continue
            
            # Skip module-level README files
            if md_file.name == "README.md" and md_file.parent.name.startswith("D-"):
                continue
            
            checks += 1
            self.report.add_violation(Violation(
                severity="low",
                category="documentation_organization",
                path=str(md_file.relative_to(self.root)),
                message=f"Documentation file in unexpected location",
                fix=f"Move to docs/ directory"
            ))
        
        self.report.metrics["documentation_organization"] = max(checks, 1)
    
    def print_report(self):
        """Print compliance report."""
        print("\n" + "=" * 80)
        print("ARCHITECTURE COMPLIANCE REPORT")
        print("=" * 80)
        print(f"\nCompliance: {self.report.compliance_percentage:.1f}%")
        print(f"Total Violations: {len(self.report.violations)}")
        
        if not self.report.violations:
            print("\n✅ No violations found! Architecture is compliant.")
            return
        
        # Group by severity
        by_severity = {}
        for v in self.report.violations:
            by_severity.setdefault(v.severity, []).append(v)
        
        for severity in ["critical", "high", "medium", "low"]:
            violations = by_severity.get(severity, [])
            if not violations:
                continue
            
            print(f"\n{severity.upper()} ({len(violations)}):")
            print("-" * 80)
            
            for v in violations:
                print(f"\n  Category: {v.category}")
                print(f"  Path: {v.path}")
                print(f"  Issue: {v.message}")
                if v.fix:
                    print(f"  Fix: {v.fix}")
        
        print("\n" + "=" * 80)
    
    def export_json(self, output_path: Path):
        """Export report as JSON."""
        data = {
            "compliance_percentage": self.report.compliance_percentage,
            "total_violations": len(self.report.violations),
            "metrics": self.report.metrics,
            "violations": [
                {
                    "severity": v.severity,
                    "category": v.category,
                    "path": v.path,
                    "message": v.message,
                    "fix": v.fix,
                }
                for v in self.report.violations
            ],
        }
        
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
        
        _log.info(f"Report exported to {output_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Architecture compliance validator")
    parser.add_argument("--component", help="Validate specific component")
    parser.add_argument("--report", action="store_true", help="Generate detailed report")
    parser.add_argument("--json", help="Export report as JSON")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="[%(levelname)s] %(message)s"
    )
    
    # Find project root
    root = Path(__file__).parent.parent.parent
    
    # Run validation
    validator = ArchitectureValidator(root)
    report = validator.validate_all()
    
    # Print report
    if args.report or args.verbose:
        validator.print_report()
    else:
        print(f"Compliance: {report.compliance_percentage:.1f}%")
        print(f"Violations: {len(report.violations)}")
    
    # Export JSON
    if args.json:
        validator.export_json(Path(args.json))
    
    # Exit with error if critical violations
    critical_violations = [v for v in report.violations if v.severity == "critical"]
    if critical_violations:
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
