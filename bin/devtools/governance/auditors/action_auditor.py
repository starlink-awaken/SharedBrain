#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Action auditor - modification requires architecture review"
Summary: Auditor for logging governance actions to JSON files
Tags:
- governance
- auditor
- logging
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Action Auditor ≡ Auditor
# 内涵 ≝ {Action, Auditor}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ActionAuditor)}
# 功能 ⊢ {Action_Auditor, Init_Action, Validate_Auditor}
# =============================================================================


from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from . import AuditFilters, AuditRecord, GovernanceAction

from . import BaseAuditor


class ActionAuditor(BaseAuditor):
    """Auditor for logging governance actions to JSON files."""

    def __init__(self, audit_log_path: str | None = None):
        super().__init__(name="action_auditor")
        self.audit_log_path = (
            Path(audit_log_path)
            if audit_log_path
            else Path.cwd() / "bin" / "devtools" / "governance" / "data" / "audit_log.json"
        )
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

    def _do_audit(self, action: GovernanceAction) -> AuditRecord:
        """Audit a governance action and create record."""
        from . import AuditRecord

        record_id = str(uuid.uuid4())

        # Create audit record
        record = AuditRecord(
            id=record_id,
            action_id=action.id,
            auditor=self.get_name(),
            action_type=action.type,
            compliance=True,  # Action auditor always logs actions as compliant
            violations=[],
            audited_at=datetime.now(),
            notes=f"Action of type '{action.type}' with scanner/fixer '{action.scanner_or_fixer}'",
        )

        # Save record to audit log
        self._save_record(record, action)

        return record

    def _do_query(self, filters: AuditFilters | None = None) -> list[AuditRecord]:
        """Query audit records with optional filters."""

        # Load all records
        records = self._load_records()

        # Apply filters
        if filters:
            records = self._apply_filters(records, filters)

        return records

    def _check_compliance(self, action: GovernanceAction) -> bool:
        """Check if action complies with policies."""
        # For action auditor, compliance is always true
        # The action is being logged, which is always compliant
        return True

    def _save_record(self, record: AuditRecord, action: GovernanceAction) -> None:
        """Save an audit record to the audit log."""
        # Load existing records
        records = self._load_records()

        # Add new record
        records.append(self._record_to_dict(record, action))

        # Save to file
        self.audit_log_path.write_text(json.dumps(records, indent=2, default=str), encoding="utf-8")

    def _load_records(self) -> list[dict]:
        """Load all audit records from the audit log."""
        if not self.audit_log_path.exists():
            return []

        try:
            with open(self.audit_log_path, encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def _record_to_dict(self, record: AuditRecord, action: GovernanceAction) -> dict:
        """Convert audit record to dictionary."""
        return {
            "id": record.id,
            "action_id": record.action_id,
            "auditor": record.auditor,
            "action_type": record.action_type,
            "compliance": record.compliance,
            "violations": record.violations,
            "audited_at": record.audited_at.isoformat() if record.audited_at else None,
            "notes": record.notes,
            "action_metadata": {
                "scanner_or_fixer": action.scanner_or_fixer,
                "status": action.status,
                "issue_count": len(action.issues),
                "fix_count": len(action.fixes),
                "metadata": action.metadata,
            },
        }

    def _apply_filters(self, records: list[dict], filters: AuditFilters) -> list[dict]:
        """Apply filters to audit records."""
        filtered = records

        if filters.action_type:
            filtered = [r for r in filtered if r.get("action_type") == filters.action_type]

        if filters.auditor:
            filtered = [r for r in filtered if r.get("auditor") == filters.auditor]

        if filters.start_time:
            start_time = filters.start_time.isoformat()
            filtered = [
                r for r in filtered if r.get("audited_at") and r["audited_at"] >= start_time
            ]

        if filters.end_time:
            end_time = filters.end_time.isoformat()
            filtered = [r for r in filtered if r.get("audited_at") and r["audited_at"] <= end_time]

        return filtered
