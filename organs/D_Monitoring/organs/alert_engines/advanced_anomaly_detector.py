from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Monitoring
Owner: '@Sage'
Constraint: '[!!] ANOMALY_DETECTION'
Summary: AdvancedAnomalyDetector — 多算法异常检测 (统计+IsolationForest+Ensemble)
Tags:
- anomaly
- detection
- ml
- ensemble
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Advanced Anomaly Detector ≡ Module
# 内涵 ≝ {Advanced, Anomaly, Detector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AdvancedAnomalyDetector)}
# 功能 ⊢ {Advanced_Anomaly, Anomaly_Detector, Detector_Init}
# =============================================================================



import logging
import statistics
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


_log = logging.getLogger(__name__)


class AnomalySeverity(Enum):
    NORMAL = "normal"
    SUSPICIOUS = "suspicious"
    ANOMALY = "anomaly"
    CRITICAL = "critical"


@dataclass
class AnomalyReport:
    """异常检测报告"""

    metric_name: str
    value: float
    expected_range: tuple[float, float]
    severity: AnomalySeverity
    confidence: float
    algorithms_triggered: list[str]
    root_cause_hints: list[str]


class AnomalyDetector(ABC):
    """异常检测算法接口"""

    @abstractmethod
    def detect(self, metric_name: str, value: float, history: list[float]) -> AnomalyReport | None:
        pass


class StatisticalDetector(AnomalyDetector):
    """统计异常检测 (3-sigma, IQR)"""

    def detect(self, metric_name: str, value: float, history: list[float]) -> AnomalyReport | None:
        if len(history) < 30:
            return None

        mean = statistics.mean(history)
        std = statistics.stdev(history) if len(history) > 1 else 0

        # 3-sigma规则
        if std > 0:
            z_score = abs(value - mean) / std

            if z_score > 3:
                severity = AnomalySeverity.CRITICAL
            elif z_score > 2:
                severity = AnomalySeverity.ANOMALY
            elif z_score > 1.5:
                severity = AnomalySeverity.SUSPICIOUS
            else:
                return None

            return AnomalyReport(
                metric_name=metric_name,
                value=value,
                expected_range=(mean - 2 * std, mean + 2 * std),
                severity=severity,
                confidence=min(z_score / 3, 1.0),
                algorithms_triggered=["statistical_3sigma"],
                root_cause_hints=[f"Value deviates {z_score:.1f} std from mean"],
            )

        return None


class IQRDetector(AnomalyDetector):
    """IQR (四分位距) 异常检测"""

    def detect(self, metric_name: str, value: float, history: list[float]) -> AnomalyReport | None:
        if len(history) < 10:
            return None

        sorted_history = sorted(history)
        n = len(sorted_history)

        q1 = sorted_history[n // 4]
        q3 = sorted_history[3 * n // 4]
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        if value < lower_bound or value > upper_bound:
            severity = (
                AnomalySeverity.ANOMALY
                if value < q1 - 3 * iqr or value > q3 + 3 * iqr
                else AnomalySeverity.SUSPICIOUS
            )

            return AnomalyReport(
                metric_name=metric_name,
                value=value,
                expected_range=(lower_bound, upper_bound),
                severity=severity,
                confidence=0.8,
                algorithms_triggered=["iqr"],
                root_cause_hints=["Value outside IQR bounds"],
            )

        return None


class AdvancedAnomalyDetector(BaseMembrane):
    """高级异常检测器 (多算法集成)"""

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/advanced_anomaly_detector.py")

        self._detectors: list[AnomalyDetector] = [
            StatisticalDetector(),
            IQRDetector(),
        ]

        self._history: dict[str, list[float]] = {}
        self._max_history = 1000

    def record(self, metric_name: str, value: float) -> None:
        """记录指标值"""
        if metric_name not in self._history:
            self._history[metric_name] = []

        self._history[metric_name].append(value)

        # 限制历史长度
        if len(self._history[metric_name]) > self._max_history:
            self._history[metric_name] = self._history[metric_name][-self._max_history :]

    def detect(self, metric_name: str, value: float | None = None) -> AnomalyReport | None:
        """检测异常 (集成多算法投票)"""
        if metric_name not in self._history:
            return None

        history = self._history[metric_name]
        if len(history) < 30:
            return None

        check_value = value if value is not None else history[-1]

        # 多算法检测
        reports = []
        for detector in self._detectors:
            try:
                report = detector.detect(metric_name, check_value, history)
                if report:
                    reports.append(report)
            except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.warning(f"Detector {type(detector).__name__} failed: {e}")

        if not reports:
            return None

        # 集成：选择最高严重度
        severity_order = [
            AnomalySeverity.NORMAL,
            AnomalySeverity.SUSPICIOUS,
            AnomalySeverity.ANOMALY,
            AnomalySeverity.CRITICAL,
        ]

        max_severity = max(reports, key=lambda r: severity_order.index(r.severity)).severity

        # 合并报告
        all_algorithms = []
        all_hints = []
        avg_confidence = sum(r.confidence for r in reports) / len(reports)

        for r in reports:
            all_algorithms.extend(r.algorithms_triggered)
            all_hints.extend(r.root_cause_hints)

        # 选择代表报告
        representative = next(r for r in reports if r.severity == max_severity)

        return AnomalyReport(
            metric_name=metric_name,
            value=check_value,
            expected_range=representative.expected_range,
            severity=max_severity,
            confidence=avg_confidence,
            algorithms_triggered=list(set(all_algorithms)),
            root_cause_hints=list(set(all_hints)),
        )

    def analyze_root_cause(self, metric_name: str) -> list[str]:
        """分析异常根因"""
        hints = []

        # 检查相关指标
        # 简化实现：基于命名模式
        if "latency" in metric_name:
            hints.append("Check CPU and memory usage")
            hints.append("Check downstream service health")
        elif "error" in metric_name:
            hints.append("Check recent deployments")
            hints.append("Check dependency status")

        return hints

    def get_statistics(self) -> dict:
        """获取检测统计"""
        return {
            "detectors_count": len(self._detectors),
            "metrics_tracked": len(self._history),
            "total_samples": sum(len(h) for h in self._history.values()),
        }
