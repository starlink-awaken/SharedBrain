from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Governance platform core interfaces - modification requires architecture review"
Summary: Core data models for the governance platform
Tags:
- governance
- data-model
- core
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


from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Issue:
    """Represents a governance issue found by a scanner."""

    id: str  # Unique ID
    scanner: str  # Scanner that found it
    type: str  # Issue type
    severity: str  # critical, high, medium, low
    file_path: str
    line_number: int
    description: str
    suggestion: str | None
    detected_at: datetime = field(default_factory=datetime.now)
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScanContext:
    """Context for scanning operations."""

    changed_files: list[str] = field(default_factory=list)
    policies: dict[str, Policy] = field(default_factory=dict)
    risk_threshold: str = "medium"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FixResult:
    """Result of a fix operation."""

    success: bool
    issue_id: str
    fixer: str
    changes_made: list[str] = field(default_factory=list)
    rollback_data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    fixed_at: datetime = field(default_factory=datetime.now)


@dataclass
class GovernanceAction:
    """Represents a governance action (scan, fix, audit)."""

    id: str
    type: str  # scan, fix, audit
    scanner_or_fixer: str
    issues: list[Issue] = field(default_factory=list)
    fixes: list[FixResult] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None
    status: str = "pending"  # pending, in_progress, completed, failed
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditRecord:
    """Audit record for governance actions."""

    id: str
    action_id: str
    auditor: str
    action_type: str
    compliance: bool  # True if action complied with policies
    violations: list[str] = field(default_factory=list)
    audited_at: datetime = field(default_factory=datetime.now)
    notes: str = ""


@dataclass
class Policy:
    """Governance policy configuration."""

    id: str
    name: str
    description: str
    scanner: str
    severity_threshold: str
    auto_fix_enabled: bool
    requires_approval: bool
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime | None = None


@dataclass
class Diagnosis:
    """Diagnosis result for an issue."""

    issue: Issue
    impact_score: float
    affected_files: list[str]
    risk_level: str  # critical, high, medium, low
    can_autofix: bool
    suggested_fixes: list[str]
    diagnosed_at: datetime = field(default_factory=datetime.now)


@dataclass
class FixSuggestion:
    """Suggested fix for an issue."""

    type: str  # auto, semi-auto, manual
    description: str
    code_diff: str | None
    risk_assessment: str
    estimated_effort: str  # minutes, hours, days
