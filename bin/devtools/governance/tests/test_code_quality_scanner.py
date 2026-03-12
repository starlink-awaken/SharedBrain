#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_code_quality_scanner.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Code Quality Scanner ≡ Test
# 内涵 ≝ {Test, Code, Quality, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestCodeQualityScanner)}
# 功能 ⊢ {Test_Code, Code_Quality, Quality_Init}
# =============================================================================


"""
Test script for code_quality_scanner.py
"""

import sys
from pathlib import Path

# Make sure we can import from bin.devtools
repo_root = Path(__file__).parent.parent.parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from bin.devtools.governance import ScanContext
from bin.devtools.governance.scanners.code_quality_scanner import CodeQualityScanner


def test_code_quality_scanner():
    """Test the code quality scanner."""
    print("Testing CodeQualityScanner...")
    scanner = CodeQualityScanner()

    # Create scan context (scan a specific file to avoid long scans)
    context = ScanContext(
        changed_files=["bin/devtools/governance/tests/test_metadata_scanner.py"],
        risk_threshold="low",
    )

    # Run scan
    issues = scanner.scan(context)

    print(f"\n✅ Scanner name: {scanner.get_name()}")
    print(f"📊 Found {len(issues)} issues")

    if issues:
        print("\n📋 Issues:")
        for i, issue in enumerate(issues[:5], 1):
            print(f"\n  {i}. {issue.file_path}:{issue.line_number}")
            print(f"     Severity: {issue.severity}")
            print(f"     Description: {issue.description}")
            print(f"     Suggestion: {issue.suggestion}")

        if len(issues) > 5:
            print(f"\n  ... and {len(issues) - 5} more issues")
    else:
        print("✅ No issues found!")

    return issues


if __name__ == "__main__":
    issues = test_code_quality_scanner()
    print("\n🎉 Test completed!")
    sys.exit(0 if not issues else 1)
