#!/usr/bin/env python3
"""
System Health Dashboard
Visualizes system health metrics in real-time.
"""

import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

# Add paths
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
)


class HealthDashboard:
    """System health metrics collector and visualizer."""

    def __init__(self, root_dir: str = None):
        self.root = Path(root_dir or Path.cwd()).resolve()
        self.metrics = {"code_quality": {}, "metadata_quality": {}, "architecture_quality": {}}

    def collect_code_quality(self) -> dict[str, Any]:
        """Collect code quality metrics."""
        print("📊 Collecting code quality metrics...")

        metrics = {}

        # Run ruff check
        try:
            result = subprocess.run(
                ["ruff", "check", str(self.root), "--output-format=json"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                try:
                    ruff_issues = json.loads(result.stdout)
                    metrics["ruff_issues"] = len(ruff_issues)
                except json.JSONDecodeError:
                    metrics["ruff_issues"] = 0
            else:
                metrics["ruff_issues"] = -1  # Error running ruff
        except (subprocess.TimeoutExpired, FileNotFoundError):
            metrics["ruff_issues"] = -1

        # Run pytest for coverage (if available)
        try:
            coverage_file = self.root / "coverage.json"
            if coverage_file.exists():
                with open(coverage_file) as f:
                    coverage_data = json.load(f)
                metrics["test_coverage"] = coverage_data.get("totals", {}).get("percent_covered", 0)
            else:
                metrics["test_coverage"] = 0  # No coverage data
        except (json.JSONDecodeError, FileNotFoundError):
            metrics["test_coverage"] = 0

        # Calculate score (0-100)
        if metrics["ruff_issues"] >= 0:
            ruff_score = max(0, 100 - metrics["ruff_issues"] * 2)
        else:
            ruff_score = 50  # Unknown

        # Weighted average
        metrics["score"] = ruff_score * 0.6 + metrics["test_coverage"] * 0.4

        self.metrics["code_quality"] = metrics
        return metrics

    def collect_metadata_quality(self) -> dict[str, Any]:
        """Collect metadata quality metrics."""
        print("📊 Collecting metadata quality metrics...")

        metrics = {}

        # Count markdown files
        md_files = list(self.root.rglob("*.md"))
        md_files = [f for f in md_files if not any(p.startswith(".") for p in f.parts)]
        metrics["total_files"] = len(md_files)

        # Check YAML frontmatter
        files_with_yaml = 0
        files_complete = 0
        missing_fields = defaultdict(int)

        for md_file in md_files:
            try:
                content = md_file.read_text(encoding="utf-8")
            except Exception:
                continue

            frontmatter_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
            if frontmatter_match:
                files_with_yaml += 1

                # Check for required fields
                frontmatter = frontmatter_match.group(1)
                fields = re.findall(r"^(\w+):", frontmatter, re.MULTILINE)

                # Determine required fields based on path
                path_str = str(md_file)
                if "/organs/" in path_str or "/Z-Core/" in path_str:
                    required = [
                        "Type",
                        "Status",
                        "Version",
                        "Owner",
                        "Layer",
                        "Constraint",
                        "Summary",
                        "Tags",
                    ]
                else:
                    required = ["Type", "Status"]

                for field in required:
                    if field not in fields:
                        missing_fields[field] += 1

                if all(f in fields for f in required):
                    files_complete += 1

        metrics["files_with_yaml"] = files_with_yaml
        metrics["files_complete"] = files_complete
        metrics["missing_fields"] = dict(missing_fields)

        # Calculate score
        if metrics["total_files"] > 0:
            metrics["compliance_rate"] = (files_with_yaml / metrics["total_files"]) * 100
            metrics["score"] = metrics["compliance_rate"]
        else:
            metrics["compliance_rate"] = 100
            metrics["score"] = 100

        self.metrics["metadata_quality"] = metrics
        return metrics

    def collect_architecture_quality(self) -> dict[str, Any]:
        """Collect architecture quality metrics."""
        print("📊 Collecting architecture quality metrics...")

        metrics = {}

        # Check directory structure
        bin_dir = self.root / "bin"
        metrics["has_ops"] = (bin_dir / "ops").exists()
        metrics["has_devtools"] = (bin_dir / "devtools").exists()
        metrics["has_examples"] = (bin_dir / "examples").exists()

        # Count tools
        if metrics["has_devtools"]:
            devtools_count = len(list((bin_dir / "devtools").glob("*.py")))
            metrics["devtools_count"] = devtools_count
        else:
            metrics["devtools_count"] = 0

        # Check for old tools/ directory
        old_tools = self.root / "tools"
        metrics["has_old_tools"] = old_tools.exists()

        # Calculate score
        structure_score = (
            sum([metrics["has_ops"], metrics["has_devtools"], metrics["has_examples"]]) / 3 * 100
        )

        migration_score = 100 if not metrics["has_old_tools"] else 50

        metrics["score"] = structure_score * 0.7 + migration_score * 0.3

        self.metrics["architecture_quality"] = metrics
        return metrics

    def display_dashboard(self):
        """Display health dashboard."""
        print("\n" + "=" * 70)
        print("🏥 SharedBrain B-OS Health Dashboard")
        print("=" * 70)

        # Overall health
        overall = (
            self.metrics["code_quality"].get("score", 0) * 0.4
            + self.metrics["metadata_quality"].get("score", 0) * 0.3
            + self.metrics["architecture_quality"].get("score", 0) * 0.3
        )

        health_icon = "🟢" if overall >= 80 else "🟡" if overall >= 60 else "🔴"
        print(f"\n🎯 Overall Health: {health_icon} {overall:.1f}%")
        print(f"   Code Quality: {self.metrics['code_quality'].get('score', 0):.1f}%")
        print(f"   Metadata Quality: {self.metrics['metadata_quality'].get('score', 0):.1f}%")
        print(
            f"   Architecture Quality: {self.metrics['architecture_quality'].get('score', 0):.1f}%"
        )

        # Code Quality
        print("\n" + "-" * 70)
        print("📝 Code Quality")
        print("-" * 70)
        cq = self.metrics["code_quality"]
        ruff_status = (
            "✅" if cq.get("ruff_issues", 0) == 0 else f"⚠️  {cq.get('ruff_issues', 0)} issues"
        )
        cov_status = f"{cq.get('test_coverage', 0):.1f}%"

        print(f"   Ruff: {ruff_status}")
        print(f"   Test Coverage: {cov_status}")

        # Metadata Quality
        print("\n" + "-" * 70)
        print("📋 Metadata Quality")
        print("-" * 70)
        mq = self.metrics["metadata_quality"]
        print(f"   Total .md Files: {mq.get('total_files', 0)}")
        print(f"   With YAML: {mq.get('files_with_yaml', 0)}")
        print(f"   Complete: {mq.get('files_complete', 0)}")
        print(f"   Compliance Rate: {mq.get('compliance_rate', 0):.1f}%")

        if mq.get("missing_fields"):
            print("\n   Missing Fields:")
            for field, count in sorted(mq["missing_fields"].items(), key=lambda x: -x[1])[:5]:
                print(f"     - {field}: {count} files")

        # Architecture Quality
        print("\n" + "-" * 70)
        print("🏗️  Architecture Quality")
        print("-" * 70)
        aq = self.metrics["architecture_quality"]
        print(f"   bin/ops/: {'✅' if aq.get('has_ops') else '❌'}")
        print(
            f"   bin/devtools/: {'✅' if aq.get('has_devtools') else '❌'} ({aq.get('devtools_count', 0)} tools)"
        )
        print(f"   bin/examples/: {'✅' if aq.get('has_examples') else '❌'}")
        print(
            f"   Old tools/ dir: {'⚠️  still exists' if aq.get('has_old_tools') else '✅ cleaned up'}"
        )

        print("\n" + "=" * 70)
        print("💡 Tip: Run 'python3 bin/devtools/health_dashboard.py' to check health")
        print("=" * 70 + "\n")

    def run(self):
        """Collect all metrics and display dashboard."""
        # Collect all metrics
        self.collect_code_quality()
        self.collect_metadata_quality()
        self.collect_architecture_quality()

        # Display
        self.display_dashboard()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Show system health dashboard")
    parser.add_argument("--root", help="Project root directory", default=None)
    args = parser.parse_args()

    dashboard = HealthDashboard(args.root)
    dashboard.run()


if __name__ == "__main__":
    main()
