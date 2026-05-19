from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L2-Immunity
Constraint: "[!!] Orchestrator - modification requires architecture review"
Summary: Governance orchestrator for coordinating scanners, fixers, and auditors
Tags:
- governance
- orchestrator
- core
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Orchestrator ≡ Orchestrator
# 内涵 ≝ {Orchestrator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Orchestrator)}
# 功能 ⊢ {Init_Orchestrator, Execute_Orchestrator, Validate_Orchestrator}
# =============================================================================


import json
import logging
import sqlite3
import subprocess
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import click

try:
    import yaml as _yaml
except ImportError:
    _yaml = None  # type: ignore[assignment]

_log = logging.getLogger(__name__)

_GOVERNANCE_ORCHESTRATOR_OPERATIONAL_ERRORS = (
    ConnectionError,
    OSError,
    RuntimeError,
    TimeoutError,
    UnicodeError,
    ValueError,
    subprocess.SubprocessError,
)

from . import AuditRecord, Diagnosis, FixResult, GovernanceAction, Issue, Policy, ScanContext
from .auditors import Auditor
from .fixers import Fixer
from .scanners import Scanner


@dataclass
class ScanResult:
    """Result of a scan operation."""

    action_id: str
    issues: list[Issue]
    scanners_run: list[str]
    scan_duration: float
    timestamp: datetime


@dataclass
class FixOperationResult:
    """Result of a fix operation."""

    action_id: str
    issues_fixed: list[str]  # Issue IDs
    issues_failed: list[str]  # Issue IDs
    fixes_applied: list[FixResult]
    fix_duration: float
    timestamp: datetime


class GovernanceOrchestrator:
    """Orchestrator for governance platform operations."""

    def __init__(self, data_dir: str | None = None):
        self.scanners: list[Scanner] = []
        self.fixers: list[Fixer] = []
        self.auditors: list[Auditor] = []

        # Default data directory
        if data_dir is None:
            data_dir = Path(__file__).parent.parent / "data"
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Load policies
        self.policies: dict[str, Policy] = {}
        self._load_policies()

    def register_scanner(self, scanner: Scanner) -> None:
        """Register a scanner."""
        self.scanners.append(scanner)

    def register_fixer(self, fixer: Fixer) -> None:
        """Register a fixer."""
        self.fixers.append(fixer)

    def register_auditor(self, auditor: Auditor) -> None:
        """Register an auditor."""
        self.auditors.append(auditor)

    async def scan(self, context: ScanContext | None = None) -> ScanResult:
        """Run all registered scanners."""
        if context is None:
            context = ScanContext()

        action_id = str(uuid.uuid4())
        start_time = datetime.now()

        # Create governance action
        action = GovernanceAction(
            id=action_id,
            type="scan",
            scanner_or_fixer="orchestrator",
            status="in_progress",
            started_at=start_time,
        )

        # Run scanners (sequentially for now since they're synchronous)
        all_issues: list[Issue] = []
        scanner_names: list[str] = []

        for scanner in self.scanners:
            result = self._run_scanner(scanner, context)
            all_issues.extend(result)
            if result:
                scanner_names.append(result[0].scanner if result else scanner.get_name())
            else:
                scanner_names.append(scanner.get_name())

        # Update action
        action.issues = all_issues
        action.status = "completed"
        action.completed_at = datetime.now()

        # Audit the scan
        for auditor in self.auditors:
            record = auditor.audit(action)
            self._save_audit_record(record)

        # Save scan result
        scan_duration = (action.completed_at - action.started_at).total_seconds()
        return ScanResult(
            action_id=action_id,
            issues=all_issues,
            scanners_run=scanner_names,
            scan_duration=scan_duration,
            timestamp=start_time,
        )

    async def fix_issues(
        self,
        issues: list[Issue],
        dry_run: bool = False,
        auto_fix: bool = False,
    ) -> FixOperationResult:
        """Fix issues using registered fixers."""
        action_id = str(uuid.uuid4())
        start_time = datetime.now()

        # Create governance action
        action = GovernanceAction(
            id=action_id,
            type="fix",
            scanner_or_fixer="orchestrator",
            issues=issues,
            status="in_progress",
            started_at=start_time,
        )

        # Match issues to fixers
        fixes_applied: list[FixResult] = []
        issues_fixed: list[str] = []
        issues_failed: list[str] = []

        for issue in issues:
            # Find appropriate fixer
            fixer = self._find_fixer(issue)
            if fixer is None:
                issues_failed.append(issue.id)
                continue

            # Check if fix is allowed
            if not auto_fix and not dry_run:
                # Manual fix - just log it
                issues_failed.append(issue.id)
                continue

            # Apply fix
            try:
                result = fixer.fix(issue, dry_run=dry_run)
                fixes_applied.append(result)
                if result.success:
                    issues_fixed.append(issue.id)
                else:
                    issues_failed.append(issue.id)
            except _GOVERNANCE_ORCHESTRATOR_OPERATIONAL_ERRORS as e:
                issues_failed.append(issue.id)
                fixes_applied.append(
                    FixResult(
                        success=False,
                        issue_id=issue.id,
                        fixer=fixer.get_name(),
                        error=str(e),
                    )
                )

        # Update action
        action.fixes = fixes_applied
        action.status = "completed"
        action.completed_at = datetime.now()

        # Audit the fix
        for auditor in self.auditors:
            record = auditor.audit(action)
            self._save_audit_record(record)

        # Save fix result
        fix_duration = (action.completed_at - action.started_at).total_seconds()
        return FixOperationResult(
            action_id=action_id,
            issues_fixed=issues_fixed,
            issues_failed=issues_failed,
            fixes_applied=fixes_applied,
            fix_duration=fix_duration,
            timestamp=start_time,
        )

    def diagnose(self, issue: Issue) -> Diagnosis:
        """Diagnose an issue."""
        # Import impact tracker if available
        try:
            # [PB-5] Canonical import — no more sys.path hacks.
            from bin.devtools.monitoring.impact_tracker import ImpactTracker

            # Run impact analysis
            tracker = ImpactTracker(Path.cwd())
            impact_tree = tracker.analyze_impact(issue.file_path)

            impact_score = impact_tree.impact_diffusion_score
            affected_files = [n.file_path for n in impact_tree.children]

        except ImportError as e:
            click.echo(f"⚠️ Impact tracker error: {e}")
            impact_score = 0.0
            affected_files = [issue.file_path]

        # Determine risk level
        risk_level = self._calculate_risk_level(issue, impact_score)

        # Determine if auto-fix is possible
        can_autofix = self._can_autofix(issue)

        # Generate suggestions
        suggested_fixes = self._generate_fix_suggestions(issue)

        return Diagnosis(
            issue=issue,
            impact_score=impact_score,
            affected_files=affected_files,
            risk_level=risk_level,
            can_autofix=can_autofix,
            suggested_fixes=suggested_fixes,
        )

    def _run_scanner(self, scanner: Scanner, context: ScanContext) -> list[Issue]:
        """Run a single scanner."""
        try:
            return scanner.scan(context)
        except _GOVERNANCE_ORCHESTRATOR_OPERATIONAL_ERRORS as e:
            click.echo(f"⚠️ Scanner {scanner.get_name()} error: {e}")
            return []

    def _find_fixer(self, issue: Issue) -> Fixer | None:
        """Find a fixer that can handle the issue."""
        for fixer in self.fixers:
            if fixer.can_fix(issue):
                return fixer
        return None

    def _calculate_risk_level(self, issue: Issue, impact_score: float) -> str:
        """Calculate risk level based on issue and impact."""
        severity_weights = {"critical": 3, "high": 2, "medium": 1, "low": 0.5}
        severity_weight = severity_weights.get(issue.severity, 1)

        # Combined score
        total_score = severity_weight * (1 + impact_score / 100)

        if total_score >= 3:
            return "critical"
        elif total_score >= 2:
            return "high"
        elif total_score >= 1:
            return "medium"
        else:
            return "low"

    def _can_autofix(self, issue: Issue) -> bool:
        """Check if issue can be auto-fixed."""
        # Find fixer
        fixer = self._find_fixer(issue)
        if fixer is None:
            return False

        # Check if auto-fix is allowed by policy
        policy = self.policies.get(issue.scanner)
        if policy and not policy.auto_fix_enabled:
            return False

        # Critical issues require approval
        if issue.severity == "critical":
            return False

        return True

    def _generate_fix_suggestions(self, issue: Issue) -> list[str]:
        """Generate fix suggestions for an issue."""
        suggestions = []

        # Use issue's suggestion if available
        if issue.suggestion:
            suggestions.append(issue.suggestion)

        # Add generic suggestions
        if issue.type == "missing_metadata":
            suggestions.append("Run: python3 bin/devtools/fix_zcore_metadata.py")
            suggestions.append("Run: python3 bin/devtools/fix_organs_metadata.py")
        elif issue.type == "hardcoded_path":
            suggestions.append("Replace with configuration value")
            suggestions.append("Update to use soft-coding pattern")
        elif issue.type == "code_quality":
            suggestions.append("Run: ruff check --fix .")
            suggestions.append("Run: ruff format .")

        return suggestions

    def _load_policies(self) -> None:
        """Load governance policies from config directory JSON/YAML files."""
        config_dirs = [
            Path(__file__).resolve().parent.parent.parent.parent / "config" / "governance",
            Path(__file__).resolve().parent.parent.parent.parent / "config",
            self.data_dir / "policies",
        ]

        loaded = 0
        for config_dir in config_dirs:
            if not config_dir.is_dir():
                continue

            # Load JSON policy files
            for json_file in config_dir.glob("*policy*.json"):
                try:
                    with open(json_file, encoding="utf-8") as f:
                        data = json.load(f)
                    policies = data if isinstance(data, list) else data.get("policies", [data])
                    for entry in policies:
                        if "id" in entry and "name" in entry:
                            policy = Policy(
                                id=entry["id"],
                                name=entry["name"],
                                description=entry.get("description", ""),
                                scanner=entry.get("scanner", ""),
                                severity_threshold=entry.get("severity_threshold", "medium"),
                                auto_fix_enabled=entry.get("auto_fix_enabled", False),
                                requires_approval=entry.get("requires_approval", True),
                            )
                            self.policies[policy.id] = policy
                            loaded += 1
                except (json.JSONDecodeError, OSError, KeyError) as e:
                    _log.warning(f"Failed to load policy file {json_file}: {e}")

            # Load YAML policy files if PyYAML available
            if _yaml is not None:
                for yaml_file in list(config_dir.glob("*policy*.yaml")) + list(
                    config_dir.glob("*policy*.yml")
                ):
                    try:
                        with open(yaml_file, encoding="utf-8") as f:
                            data = _yaml.safe_load(f)
                        if not data:
                            continue
                        policies = data if isinstance(data, list) else data.get("policies", [data])
                        for entry in policies:
                            if "id" in entry and "name" in entry:
                                policy = Policy(
                                    id=entry["id"],
                                    name=entry["name"],
                                    description=entry.get("description", ""),
                                    scanner=entry.get("scanner", ""),
                                    severity_threshold=entry.get("severity_threshold", "medium"),
                                    auto_fix_enabled=entry.get("auto_fix_enabled", False),
                                    requires_approval=entry.get("requires_approval", True),
                                )
                                self.policies[policy.id] = policy
                                loaded += 1
                    except (OSError, KeyError) as e:
                        _log.warning(f"Failed to load policy file {yaml_file}: {e}")

        if loaded:
            _log.info(f"Loaded {loaded} governance policies")
        else:
            _log.debug("No policy files found; using empty policy set")

    def _save_audit_record(self, record: AuditRecord) -> None:
        """Save audit record to SQLite database."""
        db_dir = Path(__file__).resolve().parent.parent.parent.parent / "data" / "db" / "core"
        db_dir.mkdir(parents=True, exist_ok=True)
        db_path = db_dir / "governance_audit.db"

        try:
            conn = sqlite3.connect(str(db_path))
            conn.execute(
                """CREATE TABLE IF NOT EXISTS audit_records (
                    id TEXT PRIMARY KEY,
                    action_id TEXT NOT NULL,
                    auditor TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    compliance INTEGER NOT NULL,
                    violations TEXT,
                    audited_at TEXT NOT NULL,
                    notes TEXT
                )"""
            )
            conn.execute(
                """INSERT OR REPLACE INTO audit_records
                   (id, action_id, auditor, action_type, compliance, violations, audited_at, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    record.id,
                    record.action_id,
                    record.auditor,
                    record.action_type,
                    int(record.compliance),
                    json.dumps(record.violations),
                    record.audited_at.isoformat()
                    if hasattr(record.audited_at, "isoformat")
                    else str(record.audited_at),
                    record.notes,
                ),
            )
            conn.commit()
            conn.close()
            _log.debug(f"Saved audit record {record.id}")
        except sqlite3.Error as e:
            _log.warning(f"Failed to persist audit record {record.id}: {e}")


# Singleton instance
_orchestrator: GovernanceOrchestrator | None = None


def get_orchestrator() -> GovernanceOrchestrator:
    """Get the singleton orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = GovernanceOrchestrator()
    return _orchestrator
