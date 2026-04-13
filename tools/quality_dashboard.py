#!/usr/bin/env python3
"""
Code Quality Dashboard

Generates a quality report with baseline metrics and high-level recommendations.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class QualityMetrics:
    total_files: int
    total_lines: int
    avg_file_size: float
    architecture_violations: int
    security_issues: int
    test_coverage: float
    type_coverage: float
    doc_coverage: float
    grade: str


@dataclass
class Issue:
    category: str
    severity: str
    count: int
    files: list[str]


class QualityDashboard:
    def __init__(self, project_root: Path) -> None:
        self.root = project_root
        self.metrics: dict[str, Any] = {}
        self.issues: list[Issue] = []

    def analyze(self) -> QualityMetrics:
        """Run all analyses and generate metrics."""
        print("🔍 Analyzing codebase...")

        py_files = [path for path in self.root.rglob("*.py") if "__pycache__" not in str(path)]
        total_lines = sum(len(path.read_text(encoding="utf-8").splitlines()) for path in py_files)
        avg_size = total_lines / len(py_files) if py_files else 0

        violations = self._count_architecture_violations()
        security = self._count_security_issues()
        grade = self._calculate_grade(violations, security, avg_size)

        return QualityMetrics(
            total_files=len(py_files),
            total_lines=total_lines,
            avg_file_size=avg_size,
            architecture_violations=violations,
            security_issues=security,
            test_coverage=0.0,
            type_coverage=0.0,
            doc_coverage=0.0,
            grade=grade,
        )

    def _count_architecture_violations(self) -> int:
        """Count architecture violations."""
        try:
            result = subprocess.run(
                ["python3", "bin/validate_layer_isolation.py", "--json"],
                capture_output=True,
                text=True,
                cwd=self.root,
                check=False,
            )
            data = json.loads(result.stdout or "{}")
            return int(data.get("total_violations", 0))
        except (json.JSONDecodeError, OSError, ValueError):
            return -1

    def _count_security_issues(self) -> int:
        """Count eval/exec matches across runtime modules."""
        try:
            eval_count = self._grep_python_call_count("eval(")
            exec_count = self._grep_python_call_count("exec(")
            return eval_count + exec_count
        except (OSError, ValueError):
            return -1

    def _grep_python_call_count(self, pattern: str) -> int:
        result = subprocess.run(
            ["grep", "-r", pattern, "nucleus/", "organs/", "--include=*.py"],
            capture_output=True,
            text=True,
            cwd=self.root,
            check=False,
        )
        return len([line for line in result.stdout.splitlines() if line])

    def _calculate_grade(self, violations: int, security: int, avg_size: float) -> str:
        """Calculate overall grade."""
        score = 100
        score -= violations * 2
        score -= security * 5

        if avg_size > 300:
            score -= 10
        elif avg_size > 200:
            score -= 5

        if score >= 90:
            return "A"
        if score >= 80:
            return "B"
        if score >= 70:
            return "C"
        if score >= 60:
            return "D"
        return "F"

    def generate_report(self, output_path: Path | None = None) -> dict[str, Any]:
        """Generate a JSON quality report and print a console summary."""
        metrics = self.analyze()
        report = {
            "generated_at": datetime.now().isoformat(),
            "project": "SharedBrain B-OS",
            "metrics": asdict(metrics),
            "recommendations": self._generate_recommendations(metrics),
        }

        if output_path:
            output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(f"📊 Report saved to {output_path}")

        self._print_summary(metrics)
        return report

    def _generate_recommendations(self, metrics: QualityMetrics) -> list[dict[str, str]]:
        """Generate improvement recommendations."""
        recommendations: list[dict[str, str]] = []

        if metrics.architecture_violations > 0:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "Architecture",
                    "issue": f"{metrics.architecture_violations} layer violations",
                    "action": "Refactor to use BOS-URI or facades",
                }
            )

        if metrics.security_issues > 0:
            recommendations.append(
                {
                    "priority": "CRITICAL",
                    "category": "Security",
                    "issue": f"{metrics.security_issues} security issues (eval/exec)",
                    "action": "Replace with safe alternatives immediately",
                }
            )

        if metrics.avg_file_size > 250:
            recommendations.append(
                {
                    "priority": "MEDIUM",
                    "category": "Code Quality",
                    "issue": f"Average file size {metrics.avg_file_size:.0f} lines",
                    "action": "Split large modules into smaller components",
                }
            )

        if metrics.test_coverage < 80:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "Testing",
                    "issue": f"Test coverage {metrics.test_coverage:.0f}%",
                    "action": "Add tests to reach 80% coverage",
                }
            )

        return recommendations

    def _print_summary(self, metrics: QualityMetrics) -> None:
        """Print summary to console."""
        print("\n" + "=" * 60)
        print("📊 CODE QUALITY DASHBOARD")
        print("=" * 60)

        print(f"\n📁 Files: {metrics.total_files:,} ({metrics.total_lines:,} lines)")
        print(f"📏 Avg file size: {metrics.avg_file_size:.0f} lines")
        print(f"\n🏗️  Architecture violations: {metrics.architecture_violations}")
        print(f"🔐 Security issues: {metrics.security_issues}")

        grade_color = {
            "A": "🟢",
            "B": "🟡",
            "C": "🟠",
            "D": "🔴",
            "F": "🔴",
        }
        print(f"\n{grade_color.get(metrics.grade, '⚪')} Grade: {metrics.grade}")
        print("\n" + "=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate quality dashboard")
    parser.add_argument("--output", "-o", help="Output JSON file")
    args = parser.parse_args()

    project_root = Path(__file__).parent.parent
    dashboard = QualityDashboard(project_root)
    output_path = Path(args.output) if args.output else None
    dashboard.generate_report(output_path)


if __name__ == "__main__":
    main()
