from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Regression tests for governance orchestrator exception boundaries'
Tags:
- governance
- orchestrator
- exceptions
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Orchestrator Exception Governance ≡ Test
# 内涵 ≝ {Test, Orchestrator, Exception, Governance}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestOrchestratorExceptionGovernance)}
# 功能 ⊢ {Test_Orchestrator, Orchestrator_Exception, Exception_Init}
# =============================================================================



import asyncio

import pytest

from bin.devtools.governance import FixResult, Issue, ScanContext
from bin.devtools.governance.orchestrator import GovernanceOrchestrator


class _OperationalScanner:
    def scan(self, context: ScanContext) -> list[Issue]:
        raise OSError("scanner storage unavailable")

    def get_severity(self, issue: Issue) -> str:
        return issue.severity

    def get_name(self) -> str:
        return "operational-scanner"


class _BuggyScanner:
    def scan(self, context: ScanContext) -> list[Issue]:
        raise TypeError("scanner bug")

    def get_severity(self, issue: Issue) -> str:
        return issue.severity

    def get_name(self) -> str:
        return "buggy-scanner"


class _HealthyScanner:
    def scan(self, context: ScanContext) -> list[Issue]:
        return [
            Issue(
                id="healthy-issue",
                scanner="healthy-scanner",
                type="test",
                severity="low",
                file_path="bin/devtools/governance/orchestrator.py",
                line_number=1,
                description="healthy issue",
                suggestion="none",
            )
        ]

    def get_severity(self, issue: Issue) -> str:
        return issue.severity

    def get_name(self) -> str:
        return "healthy-scanner"


class _OperationalFixer:
    def can_fix(self, issue: Issue) -> bool:
        return True

    def fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        raise OSError("fixer workspace unavailable")

    def revert(self, fix_result: FixResult) -> bool:
        return False

    def get_name(self) -> str:
        return "operational-fixer"


class _BuggyFixer:
    def can_fix(self, issue: Issue) -> bool:
        return True

    def fix(self, issue: Issue, dry_run: bool = False) -> FixResult:
        raise TypeError("fixer bug")

    def revert(self, fix_result: FixResult) -> bool:
        return False

    def get_name(self) -> str:
        return "buggy-fixer"


def _make_orchestrator(tmp_path) -> GovernanceOrchestrator:
    return GovernanceOrchestrator(data_dir=str(tmp_path / "governance-data"))


def _make_issue() -> Issue:
    return Issue(
        id="issue-1",
        scanner="scanner",
        type="test",
        severity="low",
        file_path="bin/devtools/governance/orchestrator.py",
        line_number=1,
        description="test issue",
        suggestion="fix it",
    )


def test_scan_continues_after_operational_scanner_error(tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
    orchestrator = _make_orchestrator(tmp_path)
    orchestrator.register_scanner(_OperationalScanner())
    orchestrator.register_scanner(_HealthyScanner())

    result = asyncio.run(orchestrator.scan(ScanContext()))

    assert [issue.id for issue in result.issues] == ["healthy-issue"]
    assert result.scanners_run == ["operational-scanner", "healthy-scanner"]
    assert "operational-scanner error: scanner storage unavailable" in capsys.readouterr().out


def test_scan_propagates_programming_errors(tmp_path) -> None:
    orchestrator = _make_orchestrator(tmp_path)
    orchestrator.register_scanner(_BuggyScanner())

    with pytest.raises(TypeError, match="scanner bug"):
        asyncio.run(orchestrator.scan(ScanContext()))


def test_fix_issues_records_operational_fixer_error(tmp_path) -> None:
    orchestrator = _make_orchestrator(tmp_path)
    orchestrator.register_fixer(_OperationalFixer())
    issue = _make_issue()

    result = asyncio.run(orchestrator.fix_issues([issue], dry_run=True))

    assert result.issues_fixed == []
    assert result.issues_failed == [issue.id]
    assert len(result.fixes_applied) == 1
    assert result.fixes_applied[0].fixer == "operational-fixer"
    assert result.fixes_applied[0].error == "fixer workspace unavailable"


def test_fix_issues_propagates_programming_errors(tmp_path) -> None:
    orchestrator = _make_orchestrator(tmp_path)
    orchestrator.register_fixer(_BuggyFixer())

    with pytest.raises(TypeError, match="fixer bug"):
        asyncio.run(orchestrator.fix_issues([_make_issue()], dry_run=True))
