from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Compliance Dashboard ≡ Dashboard
# 内涵 ≝ {Compliance, Dashboard}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ComplianceDashboard)}
# 功能 ⊢ {Compliance_Dashboard, Init_Compliance, Validate_Dashboard}
# =============================================================================

"""
---
Type: Tool
Status: Active
Layer: Governance
Summary: Web dashboard for architecture compliance monitoring
---

Compliance Dashboard

Web interface for monitoring architecture compliance metrics, viewing
violations, and tracking trends over time.

Usage:
    python3 bin/devtools/governance/compliance_dashboard.py
    python3 bin/devtools/governance/compliance_dashboard.py --port 8080
"""

import argparse
import logging
from pathlib import Path

from flask import Flask, jsonify, render_template_string

# Import D-Immunity components
from organs.D_Immunity.organs.audit_ledger import AuditLedger
from organs.D_Immunity.organs.static import (
    ArchitectureValidator,
    ComplianceMonitor,
)

_log = logging.getLogger(__name__)
_COMPLIANCE_DASHBOARD_ROUTE_ERRORS = (
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_COMPLIANCE_DASHBOARD_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "flask",
    "organs.D_Immunity",
)

app = Flask(__name__)

# Global state
validator = None
monitor = None
audit_ledger = None

# HTML template for dashboard
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Architecture Compliance Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .header h1 { margin-bottom: 10px; }
        .compliance-badge {
            display: inline-block;
            background: #28a745;
            color: white;
            padding: 10px 20px;
            border-radius: 5px;
            font-size: 24px;
            font-weight: bold;
            margin-top: 10px;
        }
        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .card h2 { margin-bottom: 15px; color: #333; }
        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .metric {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
        }
        .metric-value {
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
        }
        .metric-label {
            color: #666;
            margin-top: 5px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f8f9fa;
            font-weight: 600;
        }
        .btn {
            background: #667eea;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
        }
        .btn:hover { background: #5568d3; }
        .footer {
            text-align: center;
            color: #666;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Architecture Compliance Dashboard</h1>
        <p>Real-time monitoring of architecture governance</p>
        <div class="compliance-badge" id="compliance-badge">Loading...</div>
    </div>

    <div class="metrics">
        <div class="metric">
            <div class="metric-value" id="total-violations">-</div>
            <div class="metric-label">Total Violations</div>
        </div>
        <div class="metric">
            <div class="metric-value" id="files-scanned">-</div>
            <div class="metric-label">Files Scanned</div>
        </div>
        <div class="metric">
            <div class="metric-value" id="critical-violations">-</div>
            <div class="metric-label">Critical (TL4+)</div>
        </div>
        <div class="metric">
            <div class="metric-value" id="trend">-</div>
            <div class="metric-label">Trend</div>
        </div>
    </div>

    <div class="card">
        <h2>Violations by Threat Level</h2>
        <canvas id="severity-chart"></canvas>
    </div>

    <div class="card">
        <h2>Compliance by Category</h2>
        <canvas id="category-chart"></canvas>
    </div>

    <div class="card">
        <h2>Recent Violations</h2>
        <table id="violations-table">
            <thead>
                <tr>
                    <th>TL</th>
                    <th>Type</th>
                    <th>File</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody id="violations-tbody">
                <tr><td colspan="4">Loading...</td></tr>
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Actions</h2>
        <a href="/api/scan" class="btn">Run Full Scan</a>
        <a href="/api/export/json" class="btn">Export JSON</a>
        <a href="/api/export/markdown" class="btn">Export Markdown</a>
    </div>

    <div class="footer">
        <p><em>D-Immunity Architecture Governance System</em></p>
    </div>

    <script>
        // Fetch and display metrics
        async function loadMetrics() {
            try {
                const response = await fetch('/api/metrics');
                const data = await response.json();

                // Update metrics
                document.getElementById('compliance-badge').textContent =
                    (data.overall_compliance * 100).toFixed(1) + '% Compliant';
                document.getElementById('total-violations').textContent = data.total_violations;
                document.getElementById('files-scanned').textContent = data.total_files_scanned;
                document.getElementById('critical-violations').textContent =
                    (data.violations_by_severity[5] || 0) + (data.violations_by_severity[4] || 0);
                document.getElementById('trend').textContent = data.trend_direction;

                // Update severity chart
                const severityCtx = document.getElementById('severity-chart').getContext('2d');
                new Chart(severityCtx, {
                    type: 'bar',
                    data: {
                        labels: ['TL5', 'TL4', 'TL3', 'TL2', 'TL1'],
                        datasets: [{
                            label: 'Violations',
                            data: [
                                data.violations_by_severity[5] || 0,
                                data.violations_by_severity[4] || 0,
                                data.violations_by_severity[3] || 0,
                                data.violations_by_severity[2] || 0,
                                data.violations_by_severity[1] || 0
                            ],
                            backgroundColor: [
                                '#dc3545', '#fd7e14', '#ffc107', '#28a745', '#17a2b8'
                            ]
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: { y: { beginAtZero: true } }
                    }
                });

                // Update category chart
                const categoryCtx = document.getElementById('category-chart').getContext('2d');
                const categories = Object.keys(data.compliance_by_category);
                const compliance = Object.values(data.compliance_by_category);

                new Chart(categoryCtx, {
                    type: 'bar',
                    data: {
                        labels: categories.map(c => c.replace(/_/g, ' ')),
                        datasets: [{
                            label: 'Compliance %',
                            data: compliance.map(c => c * 100),
                            backgroundColor: '#667eea'
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: { y: { beginAtZero: true, max: 100 } }
                    }
                });

            } catch (error) {
                console.error('Failed to load metrics:', error);
            }
        }

        // Fetch and display violations
        async function loadViolations() {
            try {
                const response = await fetch('/api/violations');
                const violations = await response.json();

                const tbody = document.getElementById('violations-tbody');
                tbody.innerHTML = '';

                if (violations.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="4">No violations found</td></tr>';
                    return;
                }

                violations.slice(0, 10).forEach(v => {
                    const row = tbody.insertRow();
                    row.insertCell(0).textContent = 'TL' + v.threat_level;
                    row.insertCell(1).textContent = v.violation_type;
                    row.insertCell(2).textContent = v.file_path;
                    row.insertCell(3).textContent = v.description;
                });

            } catch (error) {
                console.error('Failed to load violations:', error);
            }
        }

        // Load data on page load
        window.addEventListener('load', () => {
            loadMetrics();
            loadViolations();
        });
    </script>
</body>
</html>
"""


def _is_supported_compliance_dashboard_error(error: BaseException) -> bool:
    module_name = type(error).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _COMPLIANCE_DASHBOARD_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _route_error_response(prefix: str, error: BaseException):
    _log.error("%s: %s", prefix, error)
    return jsonify({"error": str(error)}), 500


@app.route("/")
def index():
    """Render dashboard homepage."""
    return render_template_string(DASHBOARD_TEMPLATE)


@app.route("/api/metrics")
def get_metrics():
    """Get current compliance metrics."""
    try:
        result = validator.validate_all()
        return jsonify(
            {
                "overall_compliance": result.metrics.overall_compliance,
                "total_violations": result.metrics.total_violations,
                "total_files_scanned": result.metrics.total_files_scanned,
                "violations_by_severity": result.metrics.violations_by_severity,
                "compliance_by_category": result.metrics.compliance_by_category,
                "trend_direction": result.metrics.trend_direction,
            }
        )
    except _COMPLIANCE_DASHBOARD_ROUTE_ERRORS as error:
        if not _is_supported_compliance_dashboard_error(error):
            raise
        return _route_error_response("Failed to get metrics", error)


@app.route("/api/violations")
def get_violations():
    """Get list of violations."""
    try:
        result = validator.validate_all()
        violations = [
            {
                "violation_id": v.violation_id,
                "violation_type": v.violation_type,
                "threat_level": v.threat_level,
                "category": v.category,
                "file_path": str(v.file_path),
                "description": v.description,
                "justification": v.justification,
                "fix_instructions": v.fix_instructions,
            }
            for v in result.violations
        ]
        return jsonify(violations)
    except _COMPLIANCE_DASHBOARD_ROUTE_ERRORS as error:
        if not _is_supported_compliance_dashboard_error(error):
            raise
        return _route_error_response("Failed to get violations", error)


@app.route("/api/scan")
def run_scan():
    """Trigger a full compliance scan."""
    try:
        result = validator.validate_all()
        return jsonify(
            {
                "success": True,
                "compliance": result.metrics.overall_compliance,
                "violations": len(result.violations),
            }
        )
    except _COMPLIANCE_DASHBOARD_ROUTE_ERRORS as error:
        if not _is_supported_compliance_dashboard_error(error):
            raise
        return _route_error_response("Failed to run scan", error)


@app.route("/api/export/<format>")
def export_report(format):
    """Export compliance report in specified format."""
    try:
        result = validator.validate_all()

        if format == "json":
            from flask import Response

            data = {
                "compliance_percentage": result.metrics.overall_compliance,
                "total_violations": result.metrics.total_violations,
                "violations": [
                    {
                        "id": v.violation_id,
                        "type": v.violation_type,
                        "threat_level": v.threat_level,
                        "file_path": str(v.file_path),
                        "description": v.description,
                    }
                    for v in result.violations
                ],
            }
            return Response(
                jsonify(data).get_data(as_text=True),
                mimetype="application/json",
                headers={"Content-Disposition": "attachment;filename=compliance_report.json"},
            )

        elif format == "markdown":
            report = monitor.generate_report(
                result.metrics,
                [],  # Would need to query audit ledger
                format="markdown",
            )
            from flask import Response

            return Response(
                report,
                mimetype="text/markdown",
                headers={"Content-Disposition": "attachment;filename=compliance_report.md"},
            )

        else:
            return jsonify({"error": "Unsupported format"}), 400

    except ImportError as e:
        _log.error(f"Failed to export report: {e}")
        return jsonify({"error": str(e)}), 500


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Compliance dashboard web server")
    parser.add_argument("--port", type=int, default=5000, help="Port to run server on")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="[%(levelname)s] %(message)s",
    )

    # Find project root
    root = Path(__file__).parent.parent.parent

    # Initialize components
    global validator, monitor, audit_ledger
    _log.info("Initializing D-Immunity components...")
    audit_ledger = AuditLedger()
    validator = ArchitectureValidator(root_path=root, immunity_guard=None)
    monitor = ComplianceMonitor(audit_ledger=audit_ledger)

    # Run server
    _log.info(f"Starting dashboard server on http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
