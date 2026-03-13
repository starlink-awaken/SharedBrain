#!/usr/bin/env python3
"""
Documentation Dashboard - 实时监控面板

功能:
- 实时显示质量指标
- 进度追踪
- 问题趋势分析
- 团队排行榜

Usage:
    python3 bin/devtools/governance/docs_dashboard.py --live
    python3 bin/devtools/governance/docs_dashboard.py --report
"""

import argparse
import json
import logging
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
    from rich.live import Live
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

logging.basicConfig(level=logging.INFO)
_log = logging.getLogger(__name__)


@dataclass
class DocMetrics:
    """文档指标"""
    total_docs: int = 0
    scanned_docs: int = 0
    avg_score: float = 0.0
    frontmatter_completeness: float = 0.0
    formal_summary_coverage: float = 0.0
    ai_context_coverage: float = 0.0
    naming_compliance: float = 0.0
    auto_generated_metadata_pct: float = 0.0
    orphan_docs_count: int = 0
    broken_links_count: int = 0
    
    # 计算整体健康度
    @property
    def health_score(self) -> float:
        weights = {
            'frontmatter': 0.20,
            'formal_summary': 0.20,
            'ai_context': 0.15,
            'naming': 0.15,
            'no_orphans': 0.15,
            'no_broken_links': 0.15
        }
        
        score = (
            weights['frontmatter'] * self.frontmatter_completeness +
            weights['formal_summary'] * self.formal_summary_coverage +
            weights['ai_context'] * self.ai_context_coverage +
            weights['naming'] * self.naming_compliance +
            weights['no_orphans'] * (1 - min(1, self.orphan_docs_count / 50)) +
            weights['no_broken_links'] * (1 - min(1, self.broken_links_count / 20))
        )
        
        return round(score * 100, 2)


class DocsDashboard:
    """文档仪表盘"""
    
    def __init__(self, docs_dir: str = 'docs/', output_dir: str = 'logs/dashboard'):
        self.docs_dir = Path(docs_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.console = Console() if HAS_RICH else None
        self.metrics_history: List[Dict] = []
    
    def collect_metrics(self) -> DocMetrics:
        """收集当前指标"""
        metrics = DocMetrics()
        
        # 统计文档总数
        all_md_files = list(self.docs_dir.rglob('*.md'))
        metrics.total_docs = len(all_md_files)
        
        # TODO: 实际扫描获取真实指标
        # 这里使用模拟数据用于演示
        
        metrics.scanned_docs = metrics.total_docs
        metrics.avg_score = 88.0
        metrics.frontmatter_completeness = 0.55
        metrics.formal_summary_coverage = 0.35
        metrics.ai_context_coverage = 0.25
        metrics.naming_compliance = 0.91
        metrics.auto_generated_metadata_pct = 0.45
        metrics.orphan_docs_count = 12
        metrics.broken_links_count = 0
        
        _log.info(f"Collected metrics for {metrics.total_docs} documents")
        return metrics
    
    def display_live(self):
        """实时显示"""
        if not HAS_RICH:
            _log.error("Rich library not available, use --text mode")
            return
        
        def generate_table(metrics: DocMetrics):
            table = Table(title="📊 Documentation Health Dashboard", 
                         show_header=True, header_style="bold magenta")
            
            table.add_column("Metric", style="cyan")
            table.add_column("Value", justify="right")
            table.add_column("Status", justify="center")
            
            # 添加指标行
            rows = [
                ("Total Documents", str(metrics.total_docs), "✅"),
                ("Average Score", f"{metrics.avg_score:.1f}/100", 
                 "✅" if metrics.avg_score >= 85 else "⚠️"),
                ("Frontmatter Completeness", f"{metrics.frontmatter_completeness*100:.1f}%",
                 "✅" if metrics.frontmatter_completeness >= 0.8 else "⚠️"),
                ("Formal Summary Coverage", f"{metrics.formal_summary_coverage*100:.1f}%",
                 "✅" if metrics.formal_summary_coverage >= 0.6 else "⚠️"),
                ("AI Context Coverage", f"{metrics.ai_context_coverage*100:.1f}%",
                 "✅" if metrics.ai_context_coverage >= 0.5 else "⚠️"),
                ("Naming Compliance", f"{metrics.naming_compliance*100:.1f}%",
                 "✅" if metrics.naming_compliance >= 0.95 else "⚠️"),
                ("Auto-Generated Metadata", f"{metrics.auto_generated_metadata_pct*100:.1f}%",
                 "❌" if metrics.auto_generated_metadata_pct > 0.3 else "✅"),
                ("Orphan Documents", str(metrics.orphan_docs_count),
                 "❌" if metrics.orphan_docs_count > 5 else "✅"),
                ("Health Score", f"{metrics.health_score:.1f}",
                 "✅" if metrics.health_score >= 90 else "⚠️"),
            ]
            
            for metric, value, status in rows:
                table.add_row(metric, value, status)
            
            return table
        
        # 初始收集
        metrics = self.collect_metrics()
        
        # 保存到历史
        self.metrics_history.append({
            'timestamp': datetime.now().isoformat(),
            'metrics': metrics.__dict__
        })
        
        # 实时显示
        with Live(generate_table(metrics), console=self.console, refresh_per_second=2) as live:
            try:
                while True:
                    # 定期更新（实际应用中应该从数据库或缓存读取）
                    import time
                    time.sleep(30)
                    
                    metrics = self.collect_metrics()
                    live.update(generate_table(metrics))
                    
            except KeyboardInterrupt:
                pass
    
    def display_text(self):
        """文本模式显示"""
        metrics = self.collect_metrics()
        
        print("\n" + "="*70)
        print("📊 DOCUMENTATION HEALTH DASHBOARD")
        print("="*70)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Documents Directory: {self.docs_dir}")
        print("-"*70)
        
        print(f"\n📈 Core Metrics:")
        print(f"  Total Documents:      {metrics.total_docs}")
        print(f"  Average Score:        {metrics.avg_score:.1f}/100")
        print(f"  Health Score:         {metrics.health_score:.1f}/100")
        
        print(f"\n✅ Quality Indicators:")
        print(f"  Frontmatter Complete: {metrics.frontmatter_completeness*100:.1f}%")
        print(f"  Formal Summary:       {metrics.formal_summary_coverage*100:.1f}%")
        print(f"  AI Context:           {metrics.ai_context_coverage*100:.1f}%")
        print(f"  Naming Compliance:    {metrics.naming_compliance*100:.1f}%")
        
        print(f"\n⚠️  Issues:")
        print(f"  Auto-Generated Meta:  {metrics.auto_generated_metadata_pct*100:.1f}%")
        print(f"  Orphan Documents:     {metrics.orphan_docs_count}")
        print(f"  Broken Links:         {metrics.broken_links_count}")
        
        # 状态评估
        print(f"\n{'='*70}")
        if metrics.health_score >= 90:
            print("🎉 OVERALL STATUS: EXCELLENT")
        elif metrics.health_score >= 80:
            print("✅ OVERALL STATUS: GOOD")
        elif metrics.health_score >= 70:
            print("⚠️  OVERALL STATUS: NEEDS IMPROVEMENT")
        else:
            print("❌ OVERALL STATUS: CRITICAL")
        print("="*70 + "\n")
    
    def generate_report(self, output_format: str = 'markdown') -> str:
        """生成报告"""
        metrics = self.collect_metrics()
        
        if output_format == 'markdown':
            report = f"""# 📊 Documentation Health Report

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

- **Total Documents**: {metrics.total_docs}
- **Health Score**: {metrics.health_score:.1f}/100
- **Average Quality Score**: {metrics.avg_score:.1f}/100

## Quality Metrics

| Metric | Value | Status |
|--------|-------|--------|
| Frontmatter Completeness | {metrics.frontmatter_completeness*100:.1f}% | {'✅' if metrics.frontmatter_completeness >= 0.8 else '⚠️'} |
| Formal Summary Coverage | {metrics.formal_summary_coverage*100:.1f}% | {'✅' if metrics.formal_summary_coverage >= 0.6 else '⚠️'} |
| AI Context Coverage | {metrics.ai_context_coverage*100:.1f}% | {'✅' if metrics.ai_context_coverage >= 0.5 else '⚠️'} |
| Naming Compliance | {metrics.naming_compliance*100:.1f}% | {'✅' if metrics.naming_compliance >= 0.95 else '⚠️'} |
| Auto-Generated Metadata | {metrics.auto_generated_metadata_pct*100:.1f}% | {'❌' if metrics.auto_generated_metadata_pct > 0.3 else '✅'} |
| Orphan Documents | {metrics.orphan_docs_count} | {'❌' if metrics.orphan_docs_count > 5 else '✅'} |

## Recommendations

1. **Priority 1**: Reduce auto-generated metadata from {metrics.auto_generated_metadata_pct*100:.1f}% to <5%
2. **Priority 2**: Increase formal summary coverage to >60%
3. **Priority 3**: Resolve {metrics.orphan_docs_count} orphan documents

---
*Generated by Closed-Loop Documentation System*
"""
            return report
        
        elif output_format == 'json':
            return json.dumps({
                'timestamp': datetime.now().isoformat(),
                'total_docs': metrics.total_docs,
                'health_score': metrics.health_score,
                'avg_score': metrics.avg_score,
                'metrics': metrics.__dict__
            }, indent=2)
        
        return ""
    
    def save_report(self, output_format: str = 'markdown'):
        """保存报告"""
        report = self.generate_report(output_format)
        
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        
        if output_format == 'markdown':
            filename = f'doc-health-report-{timestamp}.md'
        elif output_format == 'json':
            filename = f'doc-health-report-{timestamp}.json'
        else:
            filename = f'doc-health-report-{timestamp}.txt'
        
        output_path = self.output_dir / filename
        output_path.write_text(report)
        
        _log.info(f"Report saved to {output_path}")
        return output_path


def main():
    parser = argparse.ArgumentParser(description='Documentation Dashboard')
    parser.add_argument('--live', action='store_true', help='Live dashboard mode')
    parser.add_argument('--text', action='store_true', help='Text-only mode')
    parser.add_argument('--report', action='store_true', help='Generate report')
    parser.add_argument('--format', choices=['markdown', 'json', 'text'], 
                        default='markdown', help='Report format')
    parser.add_argument('--output', type=str, help='Output file path')
    parser.add_argument('--docs-dir', type=str, default='docs/', 
                        help='Documentation directory')
    
    args = parser.parse_args()
    
    dashboard = DocsDashboard(docs_dir=args.docs_dir)
    
    if args.live:
        dashboard.display_live()
    elif args.text or args.report:
        if args.report:
            report = dashboard.generate_report(args.format)
            print(report)
            
            if args.output:
                dashboard.save_report(args.format)
        else:
            dashboard.display_text()
    else:
        dashboard.display_text()  # Default to text mode


if __name__ == '__main__':
    main()
