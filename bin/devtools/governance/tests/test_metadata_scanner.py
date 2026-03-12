#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_metadata_scanner.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metadata Scanner ≡ Test
# 内涵 ≝ {Test, Metadata, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestMetadataScanner)}
# 功能 ⊢ {Test_Metadata, Metadata_Scanner, Scanner_Init}
# =============================================================================


"""
Test script for metadata_scanner.py
"""

import sys
from pathlib import Path

# Run from SharedBrain root, so we can import directly
# The governance package should be importable as bin.devtools.governance

# Make sure we can import from bin.devtools
repo_root = Path(__file__).parent.parent.parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from bin.devtools.governance import ScanContext
from bin.devtools.governance.scanners.metadata_scanner import MetadataScanner


def test_metadata_scanner():
    """Test the metadata scanner."""
    print("Testing MetadataScanner...")
    scanner = MetadataScanner()

    # Create scan context (scan all files)
    context = ScanContext(changed_files=[], risk_threshold="low")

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
    issues = test_metadata_scanner()
    print("\n🎉 Test completed!")
    sys.exit(0 if not issues else 1)
