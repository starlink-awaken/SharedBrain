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
# Batch Auto Fix ≡ Module
# 内涵 ≝ {Batch, Auto, Fix}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BatchAutoFix)}
# 功能 ⊢ {Batch_Auto, Auto_Fix, Fix_Init}
# =============================================================================

"""
Batch Auto-Fix - 批量自动修复文档质量问题

功能:
- 扫描指定目录下的所有 Markdown 文档
- 自动修复可修复的问题 (Frontmatter 缺失、形式化摘要缺失、AI Context 缺失)
- 生成修复报告
- 支持干跑模式 (预览修复效果)

Usage:
    python3 bin/devtools/governance/batch_auto_fix.py --scan docs/ --dry-run
    python3 bin/devtools/governance/batch_auto_fix.py --scan docs/ --apply
    python3 bin/devtools/governance/batch_auto_fix.py --scan docs/20-architecture/ --min-score 70
"""


import argparse
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

from organs.D_Logos.organs.auto_fix_engine import AutoFixEngine

# [PB-5] # [PB-5] sys.path.insert removed.
from organs.D_Logos.organs.quality_probe import QualityProbe

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
_log = logging.getLogger(__name__)


class BatchAutoFix:
    """批量自动修复"""

    def __init__(self, dry_run: bool = False, min_score: float = 0.0):
        self.probe = QualityProbe()
        self.fix_engine = AutoFixEngine()
        self.dry_run = dry_run
        self.min_score = min_score
        self.stats = {
            "total_scanned": 0,
            "total_issues_found": 0,
            "total_issues_fixed": 0,
            "files_modified": 0,
            "files_skipped": 0,
            "auto_fix_success_rate": 0.0,
        }

    def run(
        self, scan_dir: Path, pattern: str = "**/*.md", exclude_patterns: list[str] | None = None
    ) -> dict:
        """执行批量修复"""

        start_time = time.time()
        _log.info(f"Starting batch auto-fix in {scan_dir}")
        _log.info(f"Dry run: {self.dry_run}, Min score: {self.min_score}")

        # 扫描所有文档
        all_files = list(scan_dir.glob(pattern))
        if exclude_patterns:
            all_files = [
                f for f in all_files if not any(ex_pat in str(f) for ex_pat in exclude_patterns)
            ]

        _log.info(f"Found {len(all_files)} markdown files")

        fix_results = []

        for i, file_path in enumerate(all_files, 1):
            if i % 50 == 0:
                _log.info(f"Processing {i}/{len(all_files)}: {file_path}")

            result = self._process_file(file_path)
            if result:
                fix_results.append(result)

        # 计算统计
        duration = time.time() - start_time
        self._calculate_stats(fix_results, duration)

        return self._generate_report(fix_results, duration)

    def _process_file(self, file_path: Path) -> dict | None:
        """处理单个文件"""
        try:
            # 1. 扫描质量问题
            scan_result = self.probe.scan(file_path)

            if not scan_result.issues:
                self.stats["files_skipped"] += 1
                return None

            # 2. 检查是否已达到最低分数
            if scan_result.score >= self.min_score:
                self.stats["files_skipped"] += 1
                return None

            self.stats["total_scanned"] += 1
            self.stats["total_issues_found"] += len(scan_result.issues)

            # 3. 应用自动修复
            results = self.fix_engine.fix_all(scan_result.issues, dry_run=self.dry_run)

            if not results or not any(r.success for r in results):
                _log.warning(f"No auto-fix applied for {file_path}")
                self.stats["files_skipped"] += 1
                return None

            # 4. 保存或预览
            if self.dry_run:
                _log.info(f"[DRY RUN] Would fix {len(results)} issues in {file_path}")
            else:
                # 应用所有成功的修复
                for result in results:
                    if result.success:
                        file_path.write_text(result.after, encoding="utf-8")
                self.stats["files_modified"] += 1
                _log.info(f"[FIXED] {file_path}: {len(results)} issues resolved")

            # 5. 验证修复效果 (重新扫描)
            post_scan = self.probe.scan(file_path)

            return {
                "file_path": str(file_path),
                "pre_score": scan_result.score,
                "post_score": post_scan.score,
                "issues_before": len(scan_result.issues),
                "issues_after": len(post_scan.issues),
                "issues_fixed": len(scan_result.issues) - len(post_scan.issues),
                "fixable_issues": [str(i.check_type) for i in scan_result.issues if i.auto_fixable],
            }

        except (OSError, RuntimeError, TypeError, ValueError, KeyError) as e:
            _log.error(f"Error processing {file_path}: {e}")
            return None

    def _calculate_stats(self, results: list[dict], duration: float):
        """计算统计信息"""
        if not results:
            return

        total_fixable = sum(len(r["fixable_issues"]) for r in results)
        total_fixed = sum(r["issues_fixed"] for r in results)

        if total_fixable > 0:
            self.stats["auto_fix_success_rate"] = total_fixed / total_fixable * 100

        self.stats["total_issues_fixed"] = total_fixed

    def _generate_report(self, results: list[dict], duration: float) -> dict:
        """生成报告"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": round(duration, 2),
            "parameters": {"dry_run": self.dry_run, "min_score": self.min_score},
            "statistics": self.stats,
            "top_improvements": sorted(
                results, key=lambda x: x["post_score"] - x["pre_score"], reverse=True
            )[:10],  # Top 10 improvements
            "all_results": results,
        }

        # 打印摘要
        print("\n" + "=" * 80)
        print("BATCH AUTO-FIX COMPLETE")
        print("=" * 80)
        print(f"Duration: {duration:.2f}s")
        print(f"Files scanned: {self.stats['total_scanned']}")
        print(f"Files modified: {self.stats['files_modified']}")
        print(f"Files skipped: {self.stats['files_skipped']}")
        print(f"Issues found: {self.stats['total_issues_found']}")
        print(f"Issues fixed: {self.stats['total_issues_fixed']}")
        print(f"Auto-fix success rate: {self.stats['auto_fix_success_rate']:.1f}%")

        if results:
            avg_pre = sum(r["pre_score"] for r in results) / len(results)
            avg_post = sum(r["post_score"] for r in results) / len(results)
            print(f"\nAverage score: {avg_pre:.2f} → {avg_post:.2f} (+{avg_post - avg_pre:.2f})")

        print("=" * 80)

        return report


def main():
    parser = argparse.ArgumentParser(description="Batch auto-fix documentation issues")
    parser.add_argument("--scan", type=str, required=True, help="Directory to scan")
    parser.add_argument("--apply", action="store_true", help="Apply fixes (default: dry-run)")
    parser.add_argument("--min-score", type=float, default=0.0, help="Skip files above this score")
    parser.add_argument("--pattern", type=str, default="**/*.md", help="File pattern")
    parser.add_argument("--output", type=str, help="Output JSON report path")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    batch_fix = BatchAutoFix(dry_run=not args.apply, min_score=args.min_score)

    scan_dir = Path(args.scan)
    if not scan_dir.exists():
        _log.error(f"Directory not found: {scan_dir}")
        sys.exit(1)

    report = batch_fix.run(scan_dir, pattern=args.pattern)

    if args.output:
        import json

        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        _log.info(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()
