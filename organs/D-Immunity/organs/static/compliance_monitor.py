"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Compliance Monitor ≡ Monitor
# 内涵 ≝ {Compliance, Monitor}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ComplianceMonitor)}
# 功能 ⊢ {Compliance_Monitor, Init_Compliance, Validate_Monitor}
# =============================================================================

"""
---
Type: Monitor
Status: Active
Layer: L3
Summary: Compliance monitoring and trend analysis for architecture governance
Owner: bos-core
Version: 1.0.0
module: compliance_monitor
organ: D-Immunity
---

Compliance Monitor Component

This module provides the ComplianceMonitor class that calculates compliance metrics,
tracks trends, and generates reports based on architecture violations logged in the
AuditLedger.

Key Features:
- Calculate overall and category-specific compliance percentages
- Track compliance trends over time
- Identify top violations
- Generate reports in multiple formats (Markdown, JSON, HTML)
"""

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import time

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)


@dataclass
class ComplianceDataPoint:
    """Single compliance measurement at a point in time.

    Attributes:
        timestamp: Unix timestamp when measurement was taken
        compliance_percentage: Compliance percentage (0.0 to 1.0)
        total_violations: Total number of violations
        violations_by_severity: Count of violations by threat level
    """

    timestamp: float
    compliance_percentage: float
    total_violations: int
    violations_by_severity: dict[int, int]


@dataclass
class ComplianceMetrics:
    """Aggregated compliance metrics.

    Attributes:
        timestamp: Unix timestamp when metrics were calculated
        overall_compliance: Overall compliance percentage (0.0 to 1.0)
        compliance_by_category: Compliance percentage by category
        violations_by_severity: Count of violations by threat level (TL1-TL5)
        total_files_scanned: Total number of files scanned
        total_violations: Total number of violations detected
        trend_direction: Compliance trend ("improving", "declining", "stable")
    """

    timestamp: float
    overall_compliance: float
    compliance_by_category: dict[str, float]
    violations_by_severity: dict[int, int]
    total_files_scanned: int
    total_violations: int
    trend_direction: str


class ComplianceMonitor(BaseMembrane):
    """Compliance monitoring and reporting for architecture governance.

    This class calculates compliance metrics from architecture violations
    logged in the AuditLedger, tracks trends over time, and generates
    reports in multiple formats.
    """

    def __init__(self, audit_ledger):
        """Initialize ComplianceMonitor.

        super().__init__()
        Args:
            audit_ledger: AuditLedger instance for querying violations
        """
        self.audit_ledger = audit_ledger
        _log.info("ComplianceMonitor initialized")

    def calculate_compliance_percentage(
        self, total_violations: int, total_checkable_items: int
    ) -> float:
        """Calculate compliance percentage.

        Args:
            total_violations: Number of violations detected
            total_checkable_items: Total number of items that could be checked

        Returns:
            Compliance percentage (0.0 to 1.0)
        """
        if total_checkable_items == 0:
            return 1.0

        compliance = max(0.0, 1.0 - (total_violations / total_checkable_items))
        return compliance

    def get_compliance_by_category(
        self, violations: list[dict]
    ) -> dict[str, float]:
        """Calculate compliance percentage by category.

        Args:
            violations: List of violation records from AuditLedger

        Returns:
            Dictionary mapping category to compliance percentage
        """
        # Count violations by category
        violations_by_category = {}
        for violation in violations:
            details = violation.get("details", {})
            if isinstance(details, str):
                try:
                    details = json.loads(details)
                except json.JSONDecodeError:
                    details = {}

            category = details.get("category", "unknown")
            violations_by_category[category] = violations_by_category.get(category, 0) + 1

        # Calculate compliance by category
        # For simplicity, we'll use a heuristic based on violation counts
        # A more sophisticated implementation would track total checkable items per category
        compliance_by_category = {}
        total_violations = len(violations)

        for category in [
            "nucleus_purity",
            "microkernel_structure",
            "test_centralization",
            "documentation_organization",
            "organization",
            "naming_conventions",
            "backward_compatibility",
            "style",
        ]:
            category_violations = violations_by_category.get(category, 0)
            if total_violations > 0:
                # Compliance = 1 - (category_violations / total_violations)
                # This is a rough estimate
                compliance = max(0.0, 1.0 - (category_violations / max(total_violations, 1)))
            else:
                compliance = 1.0
            compliance_by_category[category] = compliance

        return compliance_by_category

    def get_violations_by_severity(self, violations: list[dict]) -> dict[int, int]:
        """Count violations by threat level.

        Args:
            violations: List of violation records from AuditLedger

        Returns:
            Dictionary mapping threat level (1-5) to count
        """
        violations_by_severity = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

        for violation in violations:
            details = violation.get("details", {})
            if isinstance(details, str):
                try:
                    details = json.loads(details)
                except json.JSONDecodeError:
                    details = {}

            threat_level = details.get("threat_level", 1)
            violations_by_severity[threat_level] = violations_by_severity.get(threat_level, 0) + 1

        return violations_by_severity

    def get_compliance_trend(self, days: int = 30) -> list[ComplianceDataPoint]:
        """Get compliance trend over time.

        Args:
            days: Number of days to look back (default: 30)

        Returns:
            List of ComplianceDataPoint ordered by timestamp
        """
        # Calculate start timestamp
        time() - (days * 24 * 60 * 60)

        # Query violations from AuditLedger
        # Note: This requires implementing query_by_time_range in AuditLedger
        # For now, we'll return a placeholder
        trend_data = []

        _log.debug(f"Calculated compliance trend for last {days} days: {len(trend_data)} data points")
        return trend_data

    def identify_top_violations(self, violations: list[dict], limit: int = 10) -> list[dict]:
        """Identify top N most common violations.

        Args:
            violations: List of violation records from AuditLedger
            limit: Maximum number of violations to return (default: 10)

        Returns:
            List of violation types with counts, sorted by frequency
        """
        # Count violations by type
        violation_counts = {}
        for violation in violations:
            details = violation.get("details", {})
            if isinstance(details, str):
                try:
                    details = json.loads(details)
                except json.JSONDecodeError:
                    details = {}

            violation_type = details.get("violation_type", "UNKNOWN")
            violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1

        # Sort by count and return top N
        top_violations = sorted(
            [{"type": vtype, "count": count} for vtype, count in violation_counts.items()],
            key=lambda x: x["count"],
            reverse=True,
        )[:limit]

        _log.debug(f"Identified top {limit} violations: {len(top_violations)} types")
        return top_violations

    def generate_report(
        self,
        metrics: ComplianceMetrics,
        violations: list[dict],
        format: str = "markdown",
        output_path: Path | None = None,
    ) -> str:
        """Generate compliance report in specified format.

        Args:
            metrics: ComplianceMetrics to include in report
            violations: List of violation records
            format: Report format ("markdown", "json", or "html")
            output_path: Optional path to write report to file

        Returns:
            Report content as string
        """
        if format == "json":
            report = self._generate_json_report(metrics, violations)
        elif format == "html":
            report = self._generate_html_report(metrics, violations)
        else:  # markdown (default)
            report = self._generate_markdown_report(metrics, violations)

        # Write to file if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(report)
            _log.info(f"Report written to {output_path}")

        return report

    def _generate_markdown_report(
        self, metrics: ComplianceMetrics, violations: list[dict]
    ) -> str:
        """Generate Markdown format report.

        Args:
            metrics: ComplianceMetrics to include
            violations: List of violation records

        Returns:
            Markdown formatted report
        """
        timestamp_str = datetime.fromtimestamp(metrics.timestamp).strftime("%Y-%m-%d %H:%M:%S")
        top_violations = self.identify_top_violations(violations, limit=10)

        report = f"""# Architecture Governance Compliance Report

**Generated**: {timestamp_str}
**Overall Compliance**: {metrics.overall_compliance:.1%}
**Trend**: {metrics.trend_direction.title()}

## Summary

- **Total Files Scanned**: {metrics.total_files_scanned:,}
- **Total Violations**: {metrics.total_violations:,}
- **Compliance Percentage**: {metrics.overall_compliance:.1%}

## Violations by Severity

| Threat Level | Count | Percentage |
|--------------|-------|------------|
"""

        for tl in range(5, 0, -1):  # TL5 to TL1
            count = metrics.violations_by_severity.get(tl, 0)
            percentage = (count / max(metrics.total_violations, 1)) * 100
            report += f"| TL{tl} | {count:,} | {percentage:.1f}% |\n"

        report += "\n## Compliance by Category\n\n"
        report += "| Category | Compliance |\n"
        report += "|----------|------------|\n"

        for category, compliance in sorted(metrics.compliance_by_category.items()):
            report += f"| {category.replace('_', ' ').title()} | {compliance:.1%} |\n"

        report += "\n## Top 10 Violations\n\n"
        report += "| Rank | Violation Type | Count |\n"
        report += "|------|----------------|-------|\n"

        for i, violation in enumerate(top_violations, 1):
            report += f"| {i} | {violation['type']} | {violation['count']:,} |\n"

        report += "\n---\n\n"
        report += "*Report generated by D-Immunity Architecture Governance System*\n"

        return report

    def _generate_json_report(
        self, metrics: ComplianceMetrics, violations: list[dict]
    ) -> str:
        """Generate JSON format report.

        Args:
            metrics: ComplianceMetrics to include
            violations: List of violation records

        Returns:
            JSON formatted report
        """
        top_violations = self.identify_top_violations(violations, limit=10)

        report_data = {
            "generated_at": datetime.fromtimestamp(metrics.timestamp).isoformat(),
            "overall_compliance": metrics.overall_compliance,
            "trend": metrics.trend_direction,
            "summary": {
                "total_files_scanned": metrics.total_files_scanned,
                "total_violations": metrics.total_violations,
                "compliance_percentage": metrics.overall_compliance,
            },
            "violations_by_severity": metrics.violations_by_severity,
            "compliance_by_category": metrics.compliance_by_category,
            "top_violations": top_violations,
        }

        return json.dumps(report_data, indent=2)

    def _generate_html_report(
        self, metrics: ComplianceMetrics, violations: list[dict]
    ) -> str:
        """Generate HTML format report.

        Args:
            metrics: ComplianceMetrics to include
            violations: List of violation records

        Returns:
            HTML formatted report
        """
        timestamp_str = datetime.fromtimestamp(metrics.timestamp).strftime("%Y-%m-%d %H:%M:%S")
        top_violations = self.identify_top_violations(violations, limit=10)

        # Determine compliance color
        if metrics.overall_compliance >= 0.95:
            compliance_color = "#28a745"  # green
        elif metrics.overall_compliance >= 0.80:
            compliance_color = "#ffc107"  # yellow
        else:
            compliance_color = "#dc3545"  # red

        report = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Architecture Governance Compliance Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
        }}
        .compliance-badge {{
            display: inline-block;
            background-color: {compliance_color};
            color: white;
            padding: 10px 20px;
            border-radius: 5px;
            font-size: 24px;
            font-weight: bold;
        }}
        .card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .card h2 {{
            margin-top: 0;
            color: #333;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: 600;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Architecture Governance Compliance Report</h1>
        <p><strong>Generated:</strong> {timestamp_str}</p>
        <p><strong>Trend:</strong> {metrics.trend_direction.title()}</p>
        <div class="compliance-badge">{metrics.overall_compliance:.1%} Compliant</div>
    </div>

    <div class="card">
        <h2>Summary</h2>
        <table>
            <tr>
                <td><strong>Total Files Scanned</strong></td>
                <td>{metrics.total_files_scanned:,}</td>
            </tr>
            <tr>
                <td><strong>Total Violations</strong></td>
                <td>{metrics.total_violations:,}</td>
            </tr>
            <tr>
                <td><strong>Compliance Percentage</strong></td>
                <td>{metrics.overall_compliance:.1%}</td>
            </tr>
        </table>
    </div>

    <div class="card">
        <h2>Violations by Severity</h2>
        <table>
            <thead>
                <tr>
                    <th>Threat Level</th>
                    <th>Count</th>
                    <th>Percentage</th>
                </tr>
            </thead>
            <tbody>
"""

        for tl in range(5, 0, -1):
            count = metrics.violations_by_severity.get(tl, 0)
            percentage = (count / max(metrics.total_violations, 1)) * 100
            report += f"""                <tr>
                    <td>TL{tl}</td>
                    <td>{count:,}</td>
                    <td>{percentage:.1f}%</td>
                </tr>
"""

        report += """            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Compliance by Category</h2>
        <table>
            <thead>
                <tr>
                    <th>Category</th>
                    <th>Compliance</th>
                </tr>
            </thead>
            <tbody>
"""

        for category, compliance in sorted(metrics.compliance_by_category.items()):
            report += f"""                <tr>
                    <td>{category.replace('_', ' ').title()}</td>
                    <td>{compliance:.1%}</td>
                </tr>
"""

        report += """            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Top 10 Violations</h2>
        <table>
            <thead>
                <tr>
                    <th>Rank</th>
                    <th>Violation Type</th>
                    <th>Count</th>
                </tr>
            </thead>
            <tbody>
"""

        for i, violation in enumerate(top_violations, 1):
            report += f"""                <tr>
                    <td>{i}</td>
                    <td>{violation['type']}</td>
                    <td>{violation['count']:,}</td>
                </tr>
"""

        report += """            </tbody>
        </table>
    </div>

    <div class="footer">
        <p><em>Report generated by D-Immunity Architecture Governance System</em></p>
    </div>
</body>
</html>
"""

        return report
