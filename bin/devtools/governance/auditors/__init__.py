from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Auditor interface - modification requires architecture review"
Summary: Auditor protocol and base class for governance platform
Tags:
- governance
- auditor
- protocol
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from .. import AuditRecord, GovernanceAction, Issue


@dataclass
class AuditFilters:
    """Filters for querying audit records."""

    action_type: str | None = None
    auditor: str | None = None
    compliance: bool | None = None
    start_time: str | None = None
    end_time: str | None = None


@runtime_checkable
class Auditor(Protocol):
    """Protocol for governance auditors."""

    def audit(self, action: GovernanceAction) -> AuditRecord:
        """Audit a governance action."""
        ...

    def query(self, filters: AuditFilters) -> list[AuditRecord]:
        """Query audit records."""
        ...

    def get_name(self) -> str:
        """Get auditor name."""
        ...


class BaseAuditor(ABC):
    """Base class for auditors with common functionality."""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def _do_audit(self, action: GovernanceAction) -> AuditRecord:
        """Implementation-specific audit logic."""
        ...

    @abstractmethod
    def _do_query(self, filters: AuditFilters) -> list[AuditRecord]:
        """Implementation-specific query logic."""
        ...

    def audit(self, action: GovernanceAction) -> AuditRecord:
        """Audit a governance action."""
        record = self._do_audit(action)
        record.auditor = self.get_name()
        return record

    def query(self, filters: AuditFilters) -> list[AuditRecord]:
        """Query audit records."""
        return self._do_query(filters)

    def get_name(self) -> str:
        """Get auditor name."""
        return self.name

    def check_compliance(
        self, action: GovernanceAction, issues: list[Issue]
    ) -> tuple[bool, list[str]]:
        """Check if an action complies with governance policies."""
        violations = []

        # Check for critical issues in auto-fixes
        if action.type == "fix":
            critical_issues = [i for i in issues if i.severity == "critical"]
            if critical_issues:
                violations.append(f"Auto-fix attempted on {len(critical_issues)} critical issue(s)")

        return (len(violations) == 0, violations)
