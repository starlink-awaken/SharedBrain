"""---
Type: EvolutionMetrics
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [evolution, metrics, governance, improvement]
---"""
"""进化指标模块 - 追踪和分析系统进化指标"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class MetricPoint:
    timestamp: datetime
    metric_name: str
    value: float
    context: Dict[str, Any]


@dataclass
class EvolutionReport:
    period_start: datetime
    period_end: datetime
    metrics: Dict[str, List[MetricPoint]]
    trends: Dict[str, str]  # improving, stable, degrading
    recommendations: List[str]


class EvolutionMetricsCollector:
    """进化指标收集器"""
    
    def __init__(self):
        self._metrics: Dict[str, List[MetricPoint]] = {}
    
    def record_metric(
        self,
        metric_name: str,
        value: float,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """记录指标"""
        if metric_name not in self._metrics:
            self._metrics[metric_name] = []
        self._metrics[metric_name].append(MetricPoint(
            timestamp=datetime.utcnow(),
            metric_name=metric_name,
            value=value,
            context=context or {}
        ))
    
    def get_metric_history(
        self,
        metric_name: str,
        limit: Optional[int] = None
    ) -> List[MetricPoint]:
        """获取指标历史"""
        history = self._metrics.get(metric_name, [])
        if limit:
            return history[-limit:]
        return history
    
    def generate_report(
        self,
        period_start: datetime,
        period_end: datetime
    ) -> EvolutionReport:
        """生成进化报告"""
        report_metrics: Dict[str, List[MetricPoint]] = {}
        trends: Dict[str, str] = {}
        
        for metric_name, points in self._metrics.items():
            period_points = [
                p for p in points
                if period_start <= p.timestamp <= period_end
            ]
            if period_points:
                report_metrics[metric_name] = period_points
                # 简单趋势分析
                if len(period_points) >= 2:
                    first = period_points[0].value
                    last = period_points[-1].value
                    if last > first * 1.1:
                        trends[metric_name] = "improving"
                    elif last < first * 0.9:
                        trends[metric_name] = "degrading"
                    else:
                        trends[metric_name] = "stable"
        
        return EvolutionReport(
            period_start=period_start,
            period_end=period_end,
            metrics=report_metrics,
            trends=trends,
            recommendations=[]
        )
