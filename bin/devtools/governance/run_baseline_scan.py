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
# Run Baseline Scan ≡ Module
# 内涵 ≝ {Run, Baseline, Scan}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunBaselineScan)}
# 功能 ⊢ {Run_Baseline, Baseline_Scan, Scan_Init}
# =============================================================================

"""Baseline Scan Script - Quick analysis of documentation quality"""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from organs.D_Logos.organs.quality_probe import QualityProbe


def main():
    probe = QualityProbe()

    # 扫描 docs 目录的子集进行测试
    test_dirs = ["docs/00-overview/", "docs/10-strategy/", "docs/20-architecture/"]

    all_results = []
    for test_dir in test_dirs:
        dir_path = Path(test_dir)
        if not dir_path.exists():
            continue

        results = probe.scan_directory(dir_path, pattern="**/*.md")
        all_results.extend(results)
        print(f"Scanned {len(results)} files in {test_dir}")

    # 分析结果
    total_docs = len(all_results)
    total_issues = sum(len(result.issues) for result in all_results)
    avg_score = sum(r.score for r in all_results) / total_docs if total_docs > 0 else 0

    severity_counts = Counter(
        issue.severity.value for result in all_results for issue in result.issues
    )

    type_counts = Counter(issue.check_type for result in all_results for issue in result.issues)

    print("\n" + "=" * 70)
    print("SAMPLE BASELINE SCAN RESULTS")
    print("=" * 70)
    print(f"Total documents: {total_docs}")
    print(f"Total issues: {total_issues}")
    print(f"Average score: {avg_score:.2f}/100")
    print()

    print("Severity distribution:")
    for severity, count in sorted(severity_counts.items()):
        emoji = {"critical": "🔴", "major": "🟠", "minor": "🟡", "info": "ℹ️"}.get(severity, "⚪")
        print(f"  {emoji} {severity.upper()}: {count}")

    print()
    print("Issue types:")
    for issue_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {issue_type}: {count}")

    print()
    print("Lowest scoring documents:")
    sorted_results = sorted(all_results, key=lambda r: r.score)[:5]
    for i, result in enumerate(sorted_results, 1):
        status = "❌" if result.score < 70 else "⚠️" if result.score < 85 else "✅"
        rel_path = result.file_path.relative_to("docs/")
        print(f"{i}. {status} {rel_path} - Score: {result.score}")

    # 保存报告
    report_data = {
        "scan_timestamp": datetime.now().isoformat(),
        "sample_size": total_docs,
        "summary": {
            "total_issues": total_issues,
            "average_score": avg_score,
            "severity_distribution": dict(severity_counts),
            "type_distribution": dict(type_counts),
        },
        "lowest_scoring": [
            {"file": str(r.file_path), "score": r.score, "issues_count": len(r.issues)}
            for r in sorted_results
        ],
    }

    output_file = Path("analysis/analysis/logs/sample-baseline-report.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(report_data, f, indent=2)

    print(f"\nReport saved to: {output_file}")
    print("=" * 70)


if __name__ == "__main__":
    main()
