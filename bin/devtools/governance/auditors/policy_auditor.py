from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Policy auditor - modification requires architecture review"
Summary: Auditor for checking policy compliance
Tags:
- governance
- auditor
- policy
- compliance
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Policy Auditor ≡ Auditor
# 内涵 ≝ {Policy, Auditor}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, PolicyAuditor)}
# 功能 ⊢ {Policy_Auditor, Init_Policy, Validate_Auditor}
# =============================================================================


import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import AuditFilters, AuditRecord, GovernanceAction, Policy

from . import BaseAuditor


class PolicyAuditor(BaseAuditor):
    """Auditor for checking policy compliance."""

    def __init__(self, policy_path: str | None = None):
        super().__init__(name="policy_auditor")
        self.policy_path = (
            Path(policy_path)
            if policy_path
            else Path.cwd() / "bin" / "devtools" / "governance" / "data" / "policies.json"
        )
        self.policies = self._load_policies()

    def _do_audit(self, action: GovernanceAction) -> AuditRecord:
        """Audit a governance action for policy compliance."""
        from . import AuditRecord

        record_id = str(uuid.uuid4())

        # Check compliance with policies
        is_compliant = self._check_compliance(action)

        # Determine violations
        violations = self._get_violations(action) if not is_compliant else []

        # Create audit record
        record = AuditRecord(
            id=record_id,
            action_id=action.id,
            auditor=self.get_name(),
            action_type=action.type,
            compliance=is_compliant,
            violations=[v["reason"] for v in violations],
            audited_at=datetime.now(),
            notes=f"Checked {len(self.policies)} policies - {'Compliant' if is_compliant else 'Violations found'}",
        )

        return record

    def _do_query(self, filters: AuditFilters | None = None) -> list[AuditRecord]:
        """Query audit records with optional filters."""
        # For policy auditor, we don't store records separately
        # They are handled by the action auditor
        return []

    def _check_compliance(self, action: GovernanceAction) -> bool:
        """Check if action complies with policies."""
        severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}

        # Check against all applicable policies
        for _policy_name, policy in self.policies.items():
            # Check if policy applies to this scanner
            if policy.scanner != "all" and action.scanner_or_fixer != policy.scanner:
                continue

            # Check severity threshold
            policy_severity_level = severity_order.get(policy.severity_threshold, 2)
            for issue in action.issues:
                issue_severity_level = severity_order.get(issue.severity, 2)
                if issue_severity_level >= policy_severity_level and not policy.auto_fix_enabled:
                    return False

        return True

    def _get_violations(self, action: GovernanceAction) -> list[dict]:
        """Get policy violations for an action."""
        violations = []
        severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}

        for policy_name, policy in self.policies.items():
            if policy.scanner != "all" and action.scanner_or_fixer != policy.scanner:
                continue

            for issue in action.issues:
                policy_severity_level = severity_order.get(policy.severity_threshold, 2)
                issue_severity_level = severity_order.get(issue.severity, 2)

                if issue_severity_level >= policy_severity_level:
                    violations.append(
                        {
                            "policy": policy_name,
                            "issue_id": issue.id,
                            "severity": issue.severity,
                            "reason": f"Issue severity '{issue.severity}' exceeds policy threshold '{policy.severity_threshold}'",
                        }
                    )

        return violations

    def _load_policies(self) -> dict[str, Policy]:
        """Load policies from JSON file."""
        if not self.policy_path.exists():
            # Create default policies
            return self._create_default_policies()

        try:
            with open(self.policy_path, encoding="utf-8") as f:
                policy_data = json.load(f)

            policies = {}
            for name, data in policy_data.items():
                from .. import Policy

                policies[name] = Policy(
                    id=name,
                    name=name,
                    description=data.get("description", ""),
                    scanner=data.get("scanner", "all"),
                    severity_threshold=data.get("severity_threshold", "medium"),
                    auto_fix_enabled=data.get("auto_fix_enabled", True),
                    requires_approval=data.get("requires_approval", False),
                )

            return policies

        except json.JSONDecodeError:
            # Return default policies if file is corrupted
            return self._create_default_policies()

    def _create_default_policies(self) -> dict[str, Policy]:
        """Create default governance policies."""
        from .. import Policy

        return {
            "critical_issue_blocker": Policy(
                id="critical_issue_blocker",
                name="critical_issue_blocker",
                description="Block actions with critical severity issues",
                scanner="all",
                severity_threshold="high",
                auto_fix_enabled=False,
                requires_approval=True,
            ),
            "code_quality_auto_fix": Policy(
                id="code_quality_auto_fix",
                name="code_quality_auto_fix",
                description="Allow auto-fix for low and medium severity code quality issues",
                scanner="code_quality_scanner",
                severity_threshold="medium",
                auto_fix_enabled=True,
                requires_approval=False,
            ),
            "metadata_auto_fix": Policy(
                id="metadata_auto_fix",
                name="metadata_auto_fix",
                description="Allow auto-fix for YAML metadata issues",
                scanner="metadata_scanner",
                severity_threshold="high",
                auto_fix_enabled=True,
                requires_approval=False,
            ),
        }

    def save_policies(self) -> None:
        """Save current policies to file."""
        policy_data = {}
        for name, policy in self.policies.items():
            policy_data[name] = {
                "description": policy.description,
                "scanner": policy.scanner,
                "severity_threshold": policy.severity_threshold,
                "auto_fix_enabled": policy.auto_fix_enabled,
                "requires_approval": policy.requires_approval,
            }

        self.policy_path.parent.mkdir(parents=True, exist_ok=True)
        self.policy_path.write_text(json.dumps(policy_data, indent=2), encoding="utf-8")
