from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Protocol

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for report_generator.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Report Generator ≡ Generator
# 内涵 ≝ {Report, Generator}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ReportGenerator)}
# 功能 ⊢ {Report_Generator, Init_Report, Validate_Generator}
# =============================================================================


"""
报告生成器

负责生成日报、周报和架构治理报告。
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class MetricsCollectorLike(Protocol):
    def get_average(self, name: str, duration_seconds: int = 300) -> float | None: ...
    def get_latest(self, name: str) -> float | None: ...


class AlertManagerLike(Protocol):
    def get_status(self) -> dict[str, Any]: ...
    def get_history(self, limit: int = 100) -> list[dict[str, Any]]: ...
    def get_active_alerts(self) -> list[Any]: ...


class ReportGenerator(BaseMembrane):
    """
    报告生成器

    职责:
    1. 生成每日运维报告
    2. 生成每周治理报告
    3. 生成架构合规报告
    """

    def __init__(self, output_dir: str | None = None) -> None:
        """
        super().__init__()
        初始化报告生成器

        Args:
            output_dir: 报告输出目录
        """
        if output_dir is None:
            # Use standard PathResolver for data path
            try:
                from nucleus.Z_Microkernel.facades import get_path_resolver

                resolver = get_path_resolver()
                output_dir = str(resolver.get_db_dir() / "organs" / "immunity" / "reports")
            except ImportError:
                output_dir = str(Path(__file__).parent.parent / "data" / "reports")

        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def generate_daily_report(
        self,
        metrics_collector: MetricsCollectorLike,
        alert_manager: AlertManagerLike,
        date: str | None = None,
    ) -> dict[str, Any]:
        """
        生成每日运维报告

        Args:
            metrics_collector: 指标采集器实例
            alert_manager: 告警管理器实例
            date: 日期 (YYYY-MM-DD 格式)

        Returns:
            报告字典
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        # 计算时间范围
        end_time = datetime.now()
        start_time = end_time - timedelta(days=1)

        # 收集指标摘要
        report = {
            "report_type": "daily_operations",
            "date": date,
            "generated_at": end_time.isoformat(),
            "summary": {
                "uptime": "24h",
                "health_score": self._calculate_health_score(metrics_collector),
                "alerts": alert_manager.get_status(),
            },
            "metrics": {
                "avg_cpu": metrics_collector.get_average("system.cpu.percent") or 0,
                "avg_memory": metrics_collector.get_average("system.memory.percent") or 0,
                "total_tasks": metrics_collector.get_latest("biz.task.active_count") or 0,
                "task_success_rate": self._calculate_task_success_rate(metrics_collector),
                "window_start": start_time.isoformat(),
            },
            "incidents": alert_manager.get_history(limit=50),
            "recommendations": self._generate_recommendations(metrics_collector, alert_manager),
        }

        # 保存报告
        self._save_report(report, f"daily_{date}.json")

        return report

    def generate_weekly_governance_report(
        self,
        metrics_collector: MetricsCollectorLike,
        alert_manager: AlertManagerLike,
        week_start: str | None = None,
    ) -> dict[str, Any]:
        """
        生成每周治理报告

        Args:
            metrics_collector: 指标采集器实例
            alert_manager: 告警管理器实例
            week_start: 周开始日期 (YYYY-MM-DD 格式)

        Returns:
            报告字典
        """
        if week_start is None:
            today = datetime.now()
            week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")

        report = {
            "report_type": "weekly_governance",
            "week_start": week_start,
            "generated_at": datetime.now().isoformat(),
            "adr_changes": [],
            "debt_changes": {
                "new": 0,
                "resolved": 0,
                "total": metrics_collector.get_latest("arch.debt.total") or 0,
            },
            "compliance_violations": {"error": 0, "warning": 0},
            "test_coverage_trend": self._get_coverage_trend(metrics_collector),
            "recommendations": [],
        }

        # 保存报告
        self._save_report(report, f"weekly_{week_start}.json")

        return report

    def _calculate_health_score(self, metrics_collector: MetricsCollectorLike) -> float:
        """计算健康评分"""
        cpu = metrics_collector.get_average("system.cpu.percent") or 50
        memory = metrics_collector.get_average("system.memory.percent") or 50
        error_rate = metrics_collector.get_average("app.error.rate") or 0

        # 健康评分计算逻辑
        cpu_score = max(0, 100 - cpu)
        memory_score = max(0, 100 - memory)
        error_score = max(0, 100 - (error_rate * 100))

        return (cpu_score + memory_score + error_score) / 3

    def _calculate_task_success_rate(self, metrics_collector: MetricsCollectorLike) -> float:
        """计算任务成功率"""
        completed = metrics_collector.get_latest("biz.task.completed_count") or 0
        failed = metrics_collector.get_latest("biz.task.failed_count") or 0

        total = completed + failed
        if total == 0:
            return 100.0

        return (completed / total) * 100

    def _get_coverage_trend(self, metrics_collector: MetricsCollectorLike) -> list[float]:
        """获取覆盖率趋势 (最近 7 天)"""
        trend: list[float] = []
        for i in range(7):
            i * 24 * 60 * 60
            # 简化处理，实际应该查询历史数据
            coverage = metrics_collector.get_latest("arch.test.coverage") or 85
            trend.append(float(coverage))
        return list(reversed(trend))

    def _generate_recommendations(
        self,
        metrics_collector: MetricsCollectorLike,
        alert_manager: AlertManagerLike,
    ) -> list[str]:
        """生成运维建议"""
        recommendations = []

        cpu = metrics_collector.get_latest("system.cpu.percent") or 0
        memory = metrics_collector.get_latest("system.memory.percent") or 0
        coverage = metrics_collector.get_latest("arch.test.coverage") or 0

        if cpu > 70:
            recommendations.append("CPU 使用率较高，考虑优化性能或扩容")

        if memory > 80:
            recommendations.append("内存使用率较高，检查是否有内存泄漏")

        if coverage < 85:
            recommendations.append("测试覆盖率低于目标值 (85%)，需要补充测试")

        active_alerts = alert_manager.get_active_alerts()
        if len(active_alerts) > 3:
            recommendations.append(f"当前有 {len(active_alerts)} 个活跃告警，需要关注")

        return recommendations

    def _save_report(self, report: dict[str, Any], filename: str) -> None:
        """保存报告"""
        output_path = self._output_dir / filename

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        logger.info(f"报告已保存：{output_path}")

    def list_reports(self) -> list[str]:
        """列出所有报告"""
        return [f.name for f in self._output_dir.glob("*.json")]

    def get_report(self, filename: str) -> dict[str, Any] | None:
        """获取指定报告"""
        report_path = self._output_dir / filename

        if not report_path.exists():
            return None

        with open(report_path, encoding="utf-8") as f:
            payload = json.load(f)
            if isinstance(payload, dict):
                return payload
            return None
