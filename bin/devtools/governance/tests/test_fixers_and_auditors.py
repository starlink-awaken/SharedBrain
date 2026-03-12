#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_fixers_and_auditors.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Fixers And Auditors ≡ Test
# 内涵 ≝ {Test, Fixers, And, Auditors}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestFixersAndAuditors)}
# 功能 ⊢ {Test_Fixers, Fixers_And, And_Init}
# =============================================================================


"""
Test script for all governance fixers and auditors with orchestrator.
"""

import sys
from pathlib import Path

# Make sure we can import from bin.devtools
repo_root = Path(__file__).parent.parent.parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from bin.devtools.governance import GovernanceAction, Issue
from bin.devtools.governance.auditors.action_auditor import ActionAuditor
from bin.devtools.governance.auditors.policy_auditor import PolicyAuditor
from bin.devtools.governance.fixers.code_quality_fixer import CodeQualityFixer
from bin.devtools.governance.fixers.format_fixer import FormatFixer
from bin.devtools.governance.fixers.metadata_fixer import MetadataFixer
from bin.devtools.governance.orchestrator import get_orchestrator


def test_fixers():
    """Test all fixers."""
    print("🔧 Testing Fixers")
    print("=" * 60)

    # Create test issues
    metadata_issue = Issue(
        id="test-metadata-1",
        scanner="metadata_scanner",
        type="yaml_metadata",
        severity="high",
        file_path="tests/test_metadata.md",
        line_number=1,
        description="Missing YAML frontmatter",
        suggestion="Add YAML frontmatter to the file",
    )

    code_quality_issue = Issue(
        id="test-codequality-1",
        scanner="code_quality_scanner",
        type="code_quality",
        severity="medium",
        file_path="tests/test_code_quality.py",
        line_number=1,
        description="E501: Line too long",
        suggestion="Break the line to be under 100 characters",
        context={"ruff_code": "E501"},
    )

    format_issue = Issue(
        id="test-format-1",
        scanner="format_scanner",
        type="format",
        severity="low",
        file_path="tests/test_format.py",
        line_number=1,
        description="Poor formatting",
        suggestion="Run black to format the file",
    )

    # Test metadata fixer
    print("\n📝 Testing MetadataFixer...")
    metadata_fixer = MetadataFixer()
    can_fix = metadata_fixer.can_fix(metadata_issue)
    print(f"   Can fix metadata issue: {can_fix}")

    if can_fix:
        print("   Running dry-run fix...")
        result = metadata_fixer.fix(metadata_issue, dry_run=True)
        print(f"   Fix success: {result.success}")
        if result.success:
            print(f"   Changes: {result.changes_made}")

    # Test code quality fixer
    print("\n🔍 Testing CodeQualityFixer...")
    code_quality_fixer = CodeQualityFixer()
    can_fix = code_quality_fixer.can_fix(code_quality_issue)
    print(f"   Can fix code quality issue: {can_fix}")

    if can_fix:
        print("   Running dry-run fix...")
        result = code_quality_fixer.fix(code_quality_issue, dry_run=True)
        print(f"   Fix success: {result.success}")
        if result.success:
            print(f"   Changes: {result.changes_made}")

    # Test format fixer
    print("\n✨ Testing FormatFixer...")
    format_fixer = FormatFixer()
    can_fix = format_fixer.can_fix(format_issue)
    print(f"   Can fix format issue: {can_fix}")

    if can_fix:
        print("   Running dry-run fix...")
        result = format_fixer.fix(format_issue, dry_run=True)
        print(f"   Fix success: {result.success}")
        if result.success:
            print(f"   Changes: {result.changes_made}")


def test_auditors():
    """Test all auditors."""
    print("\n" + "=" * 60)
    print("📋 Testing Auditors")
    print("=" * 60)

    # Create test action
    test_action = GovernanceAction(
        id="test-action-1",
        type="scan",
        scanner_or_fixer="test_scanner",
        status="completed",
        metadata={"test": True},
    )

    # Test action auditor
    print("\n📝 Testing ActionAuditor...")
    action_auditor = ActionAuditor()
    record = action_auditor.audit(test_action)
    print(f"   Audit record ID: {record.id}")
    print(f"   Action ID: {record.action_id}")
    print(f"   Compliance: {record.compliance}")
    print(f"   Audited at: {record.audited_at}")

    # Test policy auditor
    print("\n🔒 Testing PolicyAuditor...")
    policy_auditor = PolicyAuditor()

    # Test with compliant action
    compliant_action = GovernanceAction(
        id="test-action-2",
        type="scan",
        scanner_or_fixer="metadata_scanner",
        status="completed",
        metadata={"test": True},
    )
    compliant_record = policy_auditor.audit(compliant_action)
    print(f"   Compliant action compliance: {compliant_record.compliance}")

    # Test with non-compliant action (critical issue)
    critical_issue = Issue(
        id="test-critical-1",
        scanner="test_scanner",
        type="test",
        severity="critical",
        file_path="test.py",
        line_number=1,
        description="Critical issue",
        suggestion="Fix immediately",
    )

    non_compliant_action = GovernanceAction(
        id="test-action-3",
        type="fix",
        scanner_or_fixer="test_fixer",
        status="completed",
        issues=[critical_issue],
        metadata={"test": True},
    )

    non_compliant_record = policy_auditor.audit(non_compliant_action)
    print(f"   Non-compliant action compliance: {non_compliant_record.compliance}")
    if non_compliant_record.violations:
        print(f"   Violations: {len(non_compliant_record.violations)}")

    # Query records from action auditor
    print("\n🔍 Querying audit records...")
    from bin.devtools.governance.auditors import AuditFilters

    records = action_auditor.query(AuditFilters(action_type="scan"))
    print(f"   Found {len(records)} audit records")


async def test_orchestrator_integration():
    """Test fixers and auditors with orchestrator."""
    print("\n" + "=" * 60)
    print("🚀 Testing Orchestrator Integration")
    print("=" * 60)

    # Get orchestrator instance
    orchestrator = get_orchestrator()

    # Register fixers
    print("\n📦 Registering fixers...")
    orchestrator.register_fixer(MetadataFixer())
    orchestrator.register_fixer(CodeQualityFixer())
    orchestrator.register_fixer(FormatFixer())
    print(f"   ✅ Registered {len(orchestrator.fixers)} fixers")

    # Register auditors
    print("\n📦 Registering auditors...")
    orchestrator.register_auditor(ActionAuditor())
    orchestrator.register_auditor(PolicyAuditor())
    print(f"   ✅ Registered {len(orchestrator.auditors)} auditors")

    # Create test issues
    test_issues = [
        Issue(
            id="test-1",
            scanner="test",
            type="test",
            severity="low",
            file_path="test.py",
            line_number=1,
            description="Test issue",
            suggestion="Fix it",
        )
    ]

    # Test fix operation (dry run)
    print("\n🔧 Testing fix operation (dry run)...")
    fix_result = await orchestrator.fix_issues(test_issues, dry_run=True, auto_fix=False)
    print(f"   Fixes attempted: {len(fix_result.fixes_applied)}")
    print(f"   Successful fixes: {len(fix_result.issues_fixed)}")
    print(f"   Failed fixes: {len(fix_result.issues_failed)}")

    if fix_result.fixes_applied:
        print("\n   Fix results:")
        for result in fix_result.fixes_applied:
            print(f"      - {result.issue_id}: {'✅' if result.success else '❌'}")
            if result.changes_made:
                print(f"        Changes: {result.changes_made}")
            if result.error:
                print(f"        Error: {result.error}")

    # Check audit records
    print("\n📋 Checking audit records...")
    action_auditor = ActionAuditor()
    from bin.devtools.governance.auditors import AuditFilters

    records = action_auditor.query(AuditFilters())
    print(f"   Total audit records: {len(records)}")


def main():
    """Run all tests."""
    print("🧪 Governance Platform Fixers & Auditors Test Suite")
    print("=" * 60)

    # Test fixers
    test_fixers()

    # Test auditors
    test_auditors()

    # Test orchestrator integration
    import asyncio

    asyncio.run(test_orchestrator_integration())

    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
