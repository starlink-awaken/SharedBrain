#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_all_scanners.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test All Scanners ≡ Test
# 内涵 ≝ {Test, All, Scanners}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestAllScanners)}
# 功能 ⊢ {Test_All, All_Scanners, Scanners_Init}
# =============================================================================


"""
Test script for all governance scanners with orchestrator.
"""

import sys
from pathlib import Path

# Make sure we can import from bin.devtools
repo_root = Path(__file__).parent.parent.parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from bin.devtools.governance import ScanContext
from bin.devtools.governance.orchestrator import get_orchestrator
from bin.devtools.governance.scanners.code_quality_scanner import CodeQualityScanner
from bin.devtools.governance.scanners.entropy_scanner import EntropyScanner
from bin.devtools.governance.scanners.impact_scanner import ImpactScanner
from bin.devtools.governance.scanners.metadata_scanner import MetadataScanner
from bin.devtools.governance.scanners.path_scanner import PathScanner


async def test_all_scanners():
    """Test all scanners with orchestrator."""
    print("🚀 Testing All Scanners with Orchestrator\n")
    print("=" * 60)

    # Get orchestrator instance
    orchestrator = get_orchestrator()

    # Register all scanners
    print("\n📦 Registering scanners...")
    orchestrator.register_scanner(MetadataScanner())
    orchestrator.register_scanner(PathScanner())
    orchestrator.register_scanner(CodeQualityScanner())
    orchestrator.register_scanner(EntropyScanner())
    orchestrator.register_scanner(ImpactScanner())
    print(f"✅ Registered {len(orchestrator.scanners)} scanners")

    # Create scan context
    context = ScanContext(
        changed_files=[
            "bin/devtools/governance/tests/test_metadata_scanner.py",
            "bin/devtools/governance/orchestrator.py",
        ],
        risk_threshold="low",
    )

    # Run scan
    print("\n🔍 Running scan...")
    scan_result = await orchestrator.scan(context)
    issues = scan_result.issues

    print("\n📊 Scan completed!")
    print(f"   Total issues found: {len(issues)}")
    print(f"   Scanners run: {', '.join(scan_result.scanners_run)}")
    print(f"   Scan duration: {scan_result.scan_duration:.2f}s")

    # Group issues by scanner
    issues_by_scanner = {}
    for issue in issues:
        scanner = issue.scanner
        if scanner not in issues_by_scanner:
            issues_by_scanner[scanner] = []
        issues_by_scanner[scanner].append(issue)

    # Print results by scanner
    print("\n" + "=" * 60)
    print("📋 Issues by Scanner:")
    print("=" * 60)

    for scanner_name, scanner_issues in issues_by_scanner.items():
        print(f"\n🔹 {scanner_name} ({len(scanner_issues)} issues)")
        print(f"   {'-' * 60}")
        for i, issue in enumerate(scanner_issues[:3], 1):
            print(f"   {i}. {issue.file_path}:{issue.line_number}")
            print(f"      Severity: {issue.severity}")
            print(f"      Description: {issue.description[:100]}")
        if len(scanner_issues) > 3:
            print(f"   ... and {len(scanner_issues) - 3} more issues")

    # Print severity summary
    print("\n" + "=" * 60)
    print("📈 Severity Summary:")
    print("=" * 60)
    severity_counts = {}
    for issue in issues:
        severity = issue.severity
        severity_counts[severity] = severity_counts.get(severity, 0) + 1

    for severity in ["critical", "high", "medium", "low"]:
        count = severity_counts.get(severity, 0)
        print(f"   {severity.upper()}: {count}")

    print("\n" + "=" * 60)
    print("✅ Test completed!")
    print("=" * 60)

    return issues


if __name__ == "__main__":
    import asyncio

    issues = asyncio.run(test_all_scanners())
    sys.exit(0 if not issues else 1)
