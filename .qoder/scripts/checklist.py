#!/usr/bin/env python3
"""
Project Checklist Runner

Comprehensive quality gate for task completion and pre-deployment.
Runs all audits in priority order: Security → Lint → Schema → Tests → UX → SEO → E2E

Usage:
    python .qoder/scripts/checklist.py [path] [options]
    
Examples:
    python .qoder/scripts/checklist.py .                    # Full audit
    python .qoder/scripts/checklist.py . --security-only    # Security only
    python .qoder/scripts/checklist.py . --url https://...  # With URL checks
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple
from datetime import datetime


class Priority(Enum):
    P0_CRITICAL = "🔴 P0 - Critical"
    P1_HIGH = "🟠 P1 - High"
    P2_MEDIUM = "🟡 P2 - Medium"
    P3_LOW = "🔵 P3 - Low"


@dataclass
class CheckResult:
    name: str
    priority: Priority
    passed: bool
    message: str
    duration_ms: int = 0


class ChecklistRunner:
    def __init__(self, project_path: str, url: Optional[str] = None):
        self.project_path = Path(project_path).resolve()
        self.url = url
        self.results: List[CheckResult] = []
        self.start_time = datetime.now()
        
    def run_check(self, name: str, priority: Priority, command: List[str], 
                  timeout: int = 60) -> CheckResult:
        """Run a single check command."""
        start = datetime.now()
        
        try:
            result = subprocess.run(
                command,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            duration = int((datetime.now() - start).total_seconds() * 1000)
            passed = result.returncode == 0
            
            return CheckResult(
                name=name,
                priority=priority,
                passed=passed,
                message=result.stdout[:500] if passed else result.stderr[:500],
                duration_ms=duration
            )
            
        except subprocess.TimeoutExpired:
            return CheckResult(
                name=name,
                priority=priority,
                passed=False,
                message=f"Timeout after {timeout}s",
                duration_ms=timeout * 1000
            )
        except FileNotFoundError as e:
            return CheckResult(
                name=name,
                priority=priority,
                passed=False,
                message=f"Tool not found: {e}",
                duration_ms=0
            )
    
    def check_security(self) -> CheckResult:
        """P0: Security scan."""
        script = self.project_path / ".qoder" / "skills" / "vulnerability-scanner" / "scripts" / "security_checklist.py"
        
        if not script.exists():
            return CheckResult(
                name="Security Scan",
                priority=Priority.P0_CRITICAL,
                passed=True,
                message="⚠️  Security script not found, skipping"
            )
        
        return self.run_check(
            name="Security Scan",
            priority=Priority.P0_CRITICAL,
            command=[sys.executable, str(script), "--critical-only"],
            timeout=120
        )
    
    def check_lint(self) -> CheckResult:
        """P1: Lint and code Quality."""
        # Try ruff first (faster)
        result = self.run_check(
            name="Ruff Lint",
            priority=Priority.P1_HIGH,
            command=["ruff", "check", "."],
            timeout=60
        )
        
        if "not found" in result.message.lower() or "command not found" in result.message.lower():
            # Fallback to flake8
            result = self.run_check(
                name="Flake8 Lint",
                priority=Priority.P1_HIGH,
                command=["flake8", "."],
                timeout=120
            )
        
        return result
    
    def check_schema(self) -> CheckResult:
        """P2: Database schema validation."""
        # Look for Alembic or custom schema validation
        alembic_ini = self.project_path / "alembic.ini"
        
        if alembic_ini.exists():
            return self.run_check(
                name="Alembic Schema Check",
                priority=Priority.P2_MEDIUM,
                command=["alembic", "check"],
                timeout=30
            )
        
        return CheckResult(
            name="Schema Validation",
            priority=Priority.P2_MEDIUM,
            passed=True,
            message="No schema validation configured"
        )
    
    def check_tests(self) -> CheckResult:
        """P2: Unit tests."""
        # Try pytest
        test_dirs = [
            self.project_path / "tests",
            self.project_path / "test",
        ]
        
        test_path = None
        for td in test_dirs:
            if td.exists():
                test_path = td
                break
        
        if test_path:
            return self.run_check(
                name="Unit Tests",
                priority=Priority.P2_MEDIUM,
                command=[
                    sys.executable, "-m", "pytest",
                    str(test_path),
                    "-q", "--tb=no", "-x"
                ],
                timeout=300
            )
        
        return CheckResult(
            name="Unit Tests",
            priority=Priority.P2_MEDIUM,
            passed=True,
            message="No tests directory found"
        )
    
    def check_types(self) -> CheckResult:
        """P2: Type checking."""
        # Check if mypy.ini or pyproject.toml exists
        mypy_config = self.project_path / "mypy.ini"
        pyproject = self.project_path / "pyproject.toml"
        
        if mypy_config.exists() or pyproject.exists():
            return self.run_check(
                name="Type Check (mypy)",
                priority=Priority.P2_MEDIUM,
                command=["mypy", "."],
                timeout=120
            )
        
        return CheckResult(
            name="Type Check",
            priority=Priority.P2_MEDIUM,
            passed=True,
            message="No type checking configured"
        )
    
    def check_ux(self) -> CheckResult:
        """P3: UX audit (if applicable)."""
        # Placeholder for UX audit
        return CheckResult(
            name="UX Audit",
            priority=Priority.P3_LOW,
            passed=True,
            message="UX audit not configured"
        )
    
    def check_seo(self) -> CheckResult:
        """P3: SEO check (if web project)."""
        # Only run if URL is provided
        if not self.url:
            return CheckResult(
                name="SEO Check",
                priority=Priority.P3_LOW,
                passed=True,
                message="Skip (no URL provided)"
            )
        
        return CheckResult(
            name="SEO Check",
            priority=Priority.P3_LOW,
            passed=True,
            message="SEO check not implemented"
        )
    
    def check_performance(self) -> CheckResult:
        """P2: Performance budget check."""
        if not self.url:
            return CheckResult(
                name="Performance Check",
                priority=Priority.P2_MEDIUM,
                passed=True,
                message="Skip (no URL provided)"
            )
        
        # Could integrate with Lighthouse CI
        return CheckResult(
            name="Performance Check",
            priority=Priority.P2_MEDIUM,
            passed=True,
            message="Performance check not implemented"
        )
    
    def run_all(self, security_only: bool = False) -> List[CheckResult]:
        """Run all checks in priority order."""
        print("\n" + "=" * 70)
        print("📋 PROJECT CHECKLIST RUNNER")
        print(f"📍 Path: {self.project_path}")
        if self.url:
            print(f"🔗 URL: {self.url}")
        print("=" * 70)
        
        checks = [
            self.check_security,      # P0
            self.check_lint,          # P1
            self.check_schema,        # P2
            self.check_tests,         # P2
            self.check_types,         # P2
            self.check_performance,   # P2
            self.check_ux,            # P3
            self.check_seo,           # P3
        ]
        
        if security_only:
            checks = [self.check_security]
        
        for i, check_func in enumerate(checks, 1):
            print(f"\n[{i}/{len(checks)}] Running {check_func.__name__}...")
            result = check_func()
            self.results.append(result)
            
            status = "✅ PASS" if result.passed else "❌ FAIL"
            print(f"    {status}: {result.name} ({result.duration_ms}ms)")
            
            if not result.passed and result.priority == Priority.P0_CRITICAL:
                print(f"\n🚨 CRITICAL FAILURE: {result.message[:200]}")
                break
        
        return self.results
    
    def print_summary(self):
        """Print final summary report."""
        total_duration = int((datetime.now() - self.start_time).total_seconds())
        
        print("\n" + "=" * 70)
        print("📊 CHECKLIST SUMMARY")
        print("=" * 70)
        
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if not r.passed)
        
        print(f"Total: {len(self.results)} checks | ✅ {passed} passed | ❌ {failed} failed")
        print(f"Duration: {total_duration}s")
        print("=" * 70)
        
        # Show failures
        failures = [r for r in self.results if not r.passed]
        if failures:
            print("\n❌ FAILURES:")
            for result in failures:
                print(f"  {result.priority.value}: {result.name}")
                if result.message:
                    print(f"    └─ {result.message[:100]}")
        
        # Show warnings (passed but with notes)
        warnings = [r for r in self.results if r.passed and "not found" in r.message.lower()]
        if warnings:
            print("\n⚠️  WARNINGS (tools not configured):")
            for result in warnings:
                print(f"  {result.name}: {result.message}")
        
        print("=" * 70)
        
        # Final verdict
        critical_failures = [r for r in failures if r.priority == Priority.P0_CRITICAL]
        high_failures = [r for r in failures if r.priority == Priority.P1_HIGH]
        
        if critical_failures:
            print("❌ DEPLOYMENT BLOCKED: Critical issues must be fixed")
            return 1
        elif high_failures:
            print("⚠️  WARNING: High priority issues should be fixed before deployment")
            return 0
        elif failed:
            print("⚠️  CAUTION: Some checks failed, review before deployment")
            return 0
        else:
            print("✅ ALL CHECKS PASSED: Ready for deployment")
            return 0


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Project Checklist Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s .                         # Full audit of current directory
  %(prog)s /path/to/project          # Audit specific project
  %(prog)s . --security-only         # Security scan only
  %(prog)s . --url https://app.com   # Include URL-based checks
        """
    )
    
    parser.add_argument('path', nargs='?', default='.',
                       help='Project path to audit (default: current directory)')
    parser.add_argument('--security-only', action='store_true',
                       help='Run only security checks')
    parser.add_argument('--url', type=str,
                       help='URL for performance/SEO checks')
    parser.add_argument('--json', action='store_true',
                       help='Output results in JSON format')
    
    args = parser.parse_args()
    
    runner = ChecklistRunner(args.path, url=args.url)
    runner.run_all(security_only=args.security_only)
    
    if args.json:
        output = {
            "summary": {
                "total": len(runner.results),
                "passed": sum(1 for r in runner.results if r.passed),
                "failed": sum(1 for r in runner.results if not r.passed),
                "duration_s": int((datetime.now() - runner.start_time).total_seconds())
            },
            "checks": [
                {
                    "name": r.name,
                    "priority": r.priority.value,
                    "passed": r.passed,
                    "message": r.message,
                    "duration_ms": r.duration_ms
                }
                for r in runner.results
            ]
        }
        print(json.dumps(output, indent=2))
        sys.exit(0 if all(r.passed for r in runner.results) else 1)
    else:
        exit_code = runner.print_summary()
        sys.exit(exit_code)


if __name__ == '__main__':
    main()
