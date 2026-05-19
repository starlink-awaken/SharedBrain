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
# Benchmark Suite ≡ Module
# 内涵 ≝ {Benchmark, Suite}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BenchmarkSuite)}
# 功能 ⊢ {Benchmark_Suite, Init_Benchmark, Validate_Suite}
# =============================================================================

"""
Benchmark Suite - 文档治理系统基准测试

功能:
- 性能基准测试 (扫描速度、修复速度)
- 质量基准测试 (分数分布、趋势分析)
- 历史数据追踪
- 自动化报告生成

Usage:
    python3 bin/devtools/governance/benchmark_suite.py --run-all
    python3 bin/devtools/governance/benchmark_suite.py --performance
    python3 bin/devtools/governance/benchmark_suite.py --quality-trend
    python3 bin/devtools/governance/benchmark_suite.py --report
"""


import argparse
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

# Add project root to path
# [PB-5] sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from organs.D_Logos.organs.quality_probe import QualityProbe

try:
    from organs.D_Logos.organs.auto_fix_engine import AutoFixEngine
except ImportError:
    AutoFixEngine = None  # type: ignore[misc, assignment]

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
_log = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """性能指标"""

    scan_speed_docs_per_second: float
    avg_scan_time_ms: float
    min_scan_time_ms: float
    max_scan_time_ms: float
    fix_speed_issues_per_second: float
    memory_usage_mb: float | None = None

    def to_dict(self) -> dict:
        return {
            "scan_speed_docs_per_second": round(self.scan_speed_docs_per_second, 2),
            "avg_scan_time_ms": round(self.avg_scan_time_ms, 2),
            "min_scan_time_ms": round(self.min_scan_time_ms, 2),
            "max_scan_time_ms": round(self.max_scan_time_ms, 2),
            "fix_speed_issues_per_second": round(self.fix_speed_issues_per_second, 2),
            "memory_usage_mb": round(self.memory_usage_mb, 2) if self.memory_usage_mb else None,
        }


@dataclass
class QualityMetrics:
    """质量指标"""

    total_documents: int
    average_score: float
    median_score: float
    std_deviation: float
    score_distribution: dict[str, int]  # 分数段分布
    pass_rate_85: float
    pass_rate_70: float
    top_issues: list[dict[str, Any]]

    def to_dict(self) -> dict:
        return {
            "total_documents": self.total_documents,
            "average_score": round(self.average_score, 2),
            "median_score": round(self.median_score, 2),
            "std_deviation": round(self.std_deviation, 2),
            "score_distribution": self.score_distribution,
            "pass_rate_85": round(self.pass_rate_85, 2),
            "pass_rate_70": round(self.pass_rate_70, 2),
            "top_issues": self.top_issues[:10],
        }


@dataclass
class BenchmarkReport:
    """基准测试报告"""

    timestamp: str
    benchmark_version: str
    performance: PerformanceMetrics
    quality: QualityMetrics
    historical_comparison: dict[str, float] | None = None
    recommendations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "benchmark_version": self.benchmark_version,
            "performance": self.performance.to_dict(),
            "quality": self.quality.to_dict(),
            "historical_comparison": self.historical_comparison,
            "recommendations": self.recommendations,
        }


class BenchmarkSuite:
    """基准测试套件"""

    VERSION = "1.0.0"

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.history_file = data_dir / "benchmark_history.json"
        self.probe = QualityProbe()

        # 确保数据目录存在
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def run_performance_benchmark(self, scan_dir: Path) -> PerformanceMetrics:
        """运行性能基准测试"""
        _log.info("Running performance benchmark")

        all_files = list(scan_dir.glob("**/*.md"))
        scan_times = []

        # 多次扫描取平均
        for _i in range(3):
            start = time.time()
            self.probe.scan_directory(scan_dir)
            duration = time.time() - start
            scan_times.append(duration * 1000)  # ms

        avg_time = sum(scan_times) / len(scan_times)
        docs_per_second = len(all_files) / (avg_time / 1000)

        # Measure actual fix speed by running the auto-fix engine on scan results
        fix_start = time.time()
        issues_fixed = 0
        if AutoFixEngine is not None:
            try:
                engine = AutoFixEngine()
                scan_results = self.probe.scan_directory(scan_dir)
                all_issues = [issue for result in scan_results for issue in result.issues]
                if all_issues:
                    fix_results = engine.fix_all(all_issues, dry_run=True)
                    issues_fixed = sum(1 for r in fix_results if r.applied)
            except (OSError, ValueError, RuntimeError) as e:
                _log.warning(f"Fix benchmark encountered an error: {e}")
        fix_duration = time.time() - fix_start
        fix_speed = issues_fixed / fix_duration if fix_duration > 0 else 0

        return PerformanceMetrics(
            scan_speed_docs_per_second=docs_per_second,
            avg_scan_time_ms=avg_time,
            min_scan_time_ms=min(scan_times),
            max_scan_time_ms=max(scan_times),
            fix_speed_issues_per_second=fix_speed,
        )

    def run_quality_benchmark(self, scan_dir: Path) -> QualityMetrics:
        """运行质量基准测试"""
        _log.info("Running quality benchmark")

        results = self.probe.scan_directory(scan_dir)
        scores = [r.score for r in results]

        if not scores:
            return QualityMetrics(
                total_documents=0,
                average_score=0,
                median_score=0,
                std_deviation=0,
                score_distribution={},
                pass_rate_85=0,
                pass_rate_70=0,
                top_issues=[],
            )

        # 计算统计
        import statistics

        avg_score = statistics.mean(scores)
        median_score = statistics.median(scores)
        std_dev = statistics.stdev(scores) if len(scores) > 1 else 0

        # 分数分布
        distribution = {
            "90-100": sum(1 for s in scores if s >= 90),
            "85-89": sum(1 for s in scores if 85 <= s < 90),
            "70-84": sum(1 for s in scores if 70 <= s < 85),
            "below_70": sum(1 for s in scores if s < 70),
        }

        # 通过率
        pass_85 = sum(1 for s in scores if s >= 85) / len(scores) * 100
        pass_70 = sum(1 for s in scores if s >= 70) / len(scores) * 100

        # Top 问题
        issue_counts = {}
        for result in results:
            for issue in result.issues:
                key = issue.check_type
                issue_counts[key] = issue_counts.get(key, 0) + 1

        top_issues = [
            {"type": k, "count": v} for k, v in sorted(issue_counts.items(), key=lambda x: -x[1])
        ]

        return QualityMetrics(
            total_documents=len(results),
            average_score=avg_score,
            median_score=median_score,
            std_deviation=std_dev,
            score_distribution=distribution,
            pass_rate_85=pass_85,
            pass_rate_70=pass_70,
            top_issues=top_issues,
        )

    def load_history(self) -> list[dict]:
        """加载历史数据"""
        if not self.history_file.exists():
            return []

        with open(self.history_file) as f:
            return json.load(f)

    def save_report(self, report: BenchmarkReport) -> None:
        """保存报告到历史"""
        history = self.load_history()
        history.append(report.to_dict())

        # 保留最近 100 次
        if len(history) > 100:
            history = history[-100:]

        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

    def generate_recommendations(self, perf: PerformanceMetrics, qual: QualityMetrics) -> list[str]:
        """生成改进建议"""
        recs = []

        # 性能建议
        if perf.scan_speed_docs_per_second < 100:
            recs.append(
                f"⚡ Scan speed is low ({perf.scan_speed_docs_per_second:.1f} docs/s). Consider parallel processing."
            )

        if perf.avg_scan_time_ms > 1000:
            recs.append(
                f"⏱️ Average scan time is high ({perf.avg_scan_time_ms:.1f}ms). Optimize regex patterns."
            )

        # 质量建议
        if qual.pass_rate_85 < 50:
            recs.append("📈 Less than 50% documents pass threshold. Run batch auto-fix campaign.")

        if qual.score_distribution.get("below_70", 0) > qual.total_documents * 0.3:
            recs.append("🔴 More than 30% documents score below 70. Prioritize critical fixes.")

        if qual.top_issues and qual.top_issues[0]["count"] > qual.total_documents * 0.5:
            recs.append(
                f"🎯 Most common issue ({qual.top_issues[0]['type']}) affects >50% of docs. Fix systematically."
            )

        if not recs:
            recs.append("✅ All metrics are healthy. Continue monitoring.")

        return recs

    def run_full_benchmark(self, scan_dir: Path) -> BenchmarkReport:
        """运行完整基准测试"""
        start_time = time.time()

        perf = self.run_performance_benchmark(scan_dir)
        qual = self.run_quality_benchmark(scan_dir)
        recs = self.generate_recommendations(perf, qual)

        # 历史对比
        history = self.load_history()
        comparison = None
        if history:
            last = history[-1]
            comparison = {
                "score_delta": qual.average_score - last["quality"]["average_score"],
                "pass_rate_delta": qual.pass_rate_85 - last["quality"]["pass_rate_85"],
                "days_since_last": (
                    datetime.now() - datetime.fromisoformat(last["timestamp"])
                ).days,
            }

        report = BenchmarkReport(
            timestamp=datetime.now().isoformat(),
            benchmark_version=self.VERSION,
            performance=perf,
            quality=qual,
            historical_comparison=comparison,
            recommendations=recs,
        )

        # 保存
        self.save_report(report)

        duration = time.time() - start_time
        _log.info(f"Benchmark complete in {duration:.2f}s")

        return report

    def print_report(self, report: BenchmarkReport) -> None:
        """打印报告"""
        print("\n" + "=" * 80)
        print("BENCHMARK SUITE REPORT")
        print("=" * 80)
        print(f"Timestamp: {report.timestamp}")
        print(f"Version: {report.benchmark_version}")
        print()

        print("PERFORMANCE METRICS:")
        print(f"  Scan Speed: {report.performance.scan_speed_docs_per_second:.1f} docs/s")
        print(f"  Avg Scan Time: {report.performance.avg_scan_time_ms:.1f}ms")
        print(
            f"  Min/Max Time: {report.performance.min_scan_time_ms:.1f}/{report.performance.max_scan_time_ms:.1f}ms"
        )
        print()

        print("QUALITY METRICS:")
        print(f"  Total Documents: {report.quality.total_documents}")
        print(f"  Average Score: {report.quality.average_score:.2f}/100")
        print(f"  Median Score: {report.quality.median_score:.2f}")
        print(f"  Std Deviation: {report.quality.std_deviation:.2f}")
        print()

        print("SCORE DISTRIBUTION:")
        for range_name, count in report.quality.score_distribution.items():
            pct = (
                count / report.quality.total_documents * 100
                if report.quality.total_documents > 0
                else 0
            )
            bar = "█" * int(pct / 5)
            print(f"  {range_name:12s}: {count:4d} ({pct:5.1f}%) {bar}")
        print()

        print("PASS RATES:")
        print(f"  ≥85 (Target): {report.quality.pass_rate_85:.1f}%")
        print(f"  ≥70 (Minimum): {report.quality.pass_rate_70:.1f}%")
        print()

        if report.historical_comparison:
            print("HISTORICAL COMPARISON:")
            delta = report.historical_comparison["score_delta"]
            sign = "+" if delta > 0 else ""
            print(f"  Score Change: {sign}{delta:.2f}")

            delta_pass = report.historical_comparison["pass_rate_delta"]
            sign = "+" if delta_pass > 0 else ""
            print(f"  Pass Rate Change: {sign}{delta_pass:.1f}%")

            days = report.historical_comparison["days_since_last"]
            print(f"  Days Since Last: {days}")
            print()

        print("RECOMMENDATIONS:")
        for rec in report.recommendations:
            print(f"  {rec}")

        print("=" * 80)


def main():
    """CLI 入口"""
    parser = argparse.ArgumentParser(description="Benchmark Suite - Performance & Quality Tracking")
    parser.add_argument("--run-all", action="store_true", help="Run full benchmark suite")
    parser.add_argument("--performance", action="store_true", help="Run performance benchmark only")
    parser.add_argument("--quality", action="store_true", help="Run quality benchmark only")
    parser.add_argument("--scan", type=str, default="docs/", help="Directory to scan")
    parser.add_argument("--data-dir", type=str, default="analysis/analysis/logs/benchmarks", help="Data directory")
    parser.add_argument("--output", type=str, help="Output JSON file")

    args = parser.parse_args()

    scan_dir = Path(args.scan)
    data_dir = Path(args.data_dir)

    suite = BenchmarkSuite(data_dir)

    if args.run_all or (not args.performance and not args.quality):
        report = suite.run_full_benchmark(scan_dir)
        suite.print_report(report)

        if args.output:
            with open(args.output, "w") as f:
                json.dump(report.to_dict(), f, indent=2)
            print(f"\nReport saved to: {args.output}")

    elif args.performance:
        perf = suite.run_performance_benchmark(scan_dir)
        print("\nPerformance Benchmark:")
        print(f"  Scan Speed: {perf.scan_speed_docs_per_second:.1f} docs/s")
        print(f"  Avg Time: {perf.avg_scan_time_ms:.1f}ms")

    elif args.quality:
        qual = suite.run_quality_benchmark(scan_dir)
        print("\nQuality Benchmark:")
        print(f"  Total Docs: {qual.total_documents}")
        print(f"  Avg Score: {qual.average_score:.2f}")
        print(f"  Pass Rate (≥85): {qual.pass_rate_85:.1f}%")


if __name__ == "__main__":
    main()
