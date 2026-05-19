from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Monitoring
Owner: '@Builder'
Constraint: '[!!] SLO_OPTIMIZATION'
Summary: IntelligentSLOEngine — 自动基线学习、动态阈值调整、多维度关联
Tags:
- slo
- baseline
- ml
- anomaly
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Intelligent Slo Engine ≡ Engine
# 内涵 ≝ {Intelligent, Slo, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IntelligentSloEngine)}
# 功能 ⊢ {Intelligent_Slo, Slo_Engine, Engine_Init}
# =============================================================================



import logging
import statistics
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


_log = logging.getLogger(__name__)


@dataclass
class BaselineProfile:
    """基线配置档案"""

    endpoint: str
    mean_latency: float
    std_latency: float
    p50_latency: float
    p95_latency: float
    p99_latency: float
    learned_at: float
    sample_count: int
    seasonal_pattern: dict = field(default_factory=dict)


@dataclass
class SLODefinition:
    """SLO定义"""

    endpoint: str
    target_p95_ms: float
    target_p99_ms: float
    target_availability: float
    threshold_adjustment: float = 1.0  # 动态调整因子

    def get_effective_thresholds(self) -> tuple[float, float]:
        """获取有效阈值"""
        return (
            self.target_p95_ms * self.threshold_adjustment,
            self.target_p99_ms * self.threshold_adjustment,
        )


class BaselineLearner(ABC):
    """基线学习算法接口"""

    @abstractmethod
    def learn(self, endpoint: str, history: list[float]) -> BaselineProfile:
        pass


class StatisticalBaselineLearner(BaselineLearner):
    """统计基线学习 (默认)"""

    def learn(self, endpoint: str, history: list[float]) -> BaselineProfile:
        if not history:
            raise ValueError("Empty history")

        sorted_history = sorted(history)
        n = len(sorted_history)

        return BaselineProfile(
            endpoint=endpoint,
            mean_latency=statistics.mean(history),
            std_latency=statistics.stdev(history) if n > 1 else 0,
            p50_latency=sorted_history[n // 2],
            p95_latency=sorted_history[int(n * 0.95)],
            p99_latency=sorted_history[int(n * 0.99)],
            learned_at=time.time(),
            sample_count=n,
        )


class IntelligentSLOEngine(BaseMembrane):
    """智能SLO引擎

    核心功能:
    - 自动基线学习 (统计方法)
    - 动态阈值调整 (基于误报率)
    - 多维度关联分析
    """

    def __init__(self, root: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/intelligent_slo_engine.py")
        self.root = Path(root or ".")

        self._baselines: dict[str, BaselineProfile] = {}
        self._slos: dict[str, SLODefinition] = {}
        self._metrics_history: dict[str, deque] = {}
        self._alert_history: list[dict] = []

        # 默认使用统计学习
        self._learner: BaselineLearner = StatisticalBaselineLearner()

    def record_metric(self, endpoint: str, latency_ms: float, success: bool) -> None:
        """记录指标"""
        if endpoint not in self._metrics_history:
            self._metrics_history[endpoint] = deque(maxlen=10000)  # 保留最近1万条

        self._metrics_history[endpoint].append(
            {
                "timestamp": time.time(),
                "latency_ms": latency_ms,
                "success": success,
            }
        )

    def learn_baseline(self, endpoint: str, history_days: int = 14) -> BaselineProfile | None:
        """从历史数据学习基线"""
        if endpoint not in self._metrics_history:
            _log.warning(f"No history for {endpoint}")
            return None

        cutoff = time.time() - (history_days * 86400)
        latencies = [
            m["latency_ms"] for m in self._metrics_history[endpoint] if m["timestamp"] > cutoff
        ]

        if len(latencies) < 100:
            _log.warning(f"Insufficient data for {endpoint}: {len(latencies)} samples")
            return None

        profile = self._learner.learn(endpoint, latencies)
        self._baselines[endpoint] = profile

        _log.info(f"Learned baseline for {endpoint}: p95={profile.p95_latency:.1f}ms")
        return profile

    def adjust_threshold(
        self, endpoint: str, false_positive_rate: float, false_negative_rate: float
    ) -> float:
        """基于误报率动态调整阈值"""
        if endpoint not in self._slos:
            return 1.0

        slo = self._slos[endpoint]

        # 误报率高 → 放宽阈值 (增加adjustment)
        # 漏报率高 → 收紧阈值 (减少adjustment)
        if false_positive_rate > 0.2:  # >20% 误报
            adjustment = min(slo.threshold_adjustment * 1.1, 1.5)
        elif false_negative_rate > 0.1:  # >10% 漏报
            adjustment = max(slo.threshold_adjustment * 0.9, 0.5)
        else:
            adjustment = slo.threshold_adjustment

        slo.threshold_adjustment = adjustment
        _log.info(f"Adjusted threshold for {endpoint}: {adjustment:.2f}")
        return adjustment

    def analyze_correlation(self, endpoints: list[str]) -> dict:
        """分析多维度关联"""
        correlations = {}

        for i, ep1 in enumerate(endpoints):
            for ep2 in endpoints[i + 1 :]:
                corr = self._calculate_correlation(ep1, ep2)
                if abs(corr) > 0.7:  # 强相关
                    correlations[f"{ep1}-{ep2}"] = corr

        return correlations

    def _calculate_correlation(self, ep1: str, ep2: str) -> float:
        """计算两个端点的延迟相关性"""
        if ep1 not in self._metrics_history or ep2 not in self._metrics_history:
            return 0.0

        # 简化实现：基于最近100个点的相关性
        latencies1 = [m["latency_ms"] for m in list(self._metrics_history[ep1])[-100:]]
        latencies2 = [m["latency_ms"] for m in list(self._metrics_history[ep2])[-100:]]

        if len(latencies1) != len(latencies2) or len(latencies1) < 2:
            return 0.0

        # 皮尔逊相关系数
        mean1, mean2 = statistics.mean(latencies1), statistics.mean(latencies2)

        numerator = sum(
            (x - mean1) * (y - mean2) for x, y in zip(latencies1, latencies2, strict=False)
        )
        denom1 = sum((x - mean1) ** 2 for x in latencies1) ** 0.5
        denom2 = sum((y - mean2) ** 2 for y in latencies2) ** 0.5

        if denom1 == 0 or denom2 == 0:
            return 0.0

        return numerator / (denom1 * denom2)

    def evaluate_slo(self, endpoint: str) -> dict:
        """评估当前SLO状态"""
        if endpoint not in self._slos:
            return {"error": "No SLO defined"}

        slo = self._slos[endpoint]
        effective_p95, effective_p99 = slo.get_effective_thresholds()

        # 检查最近5分钟
        cutoff = time.time() - 300
        recent = [m for m in self._metrics_history.get(endpoint, []) if m["timestamp"] > cutoff]

        if not recent:
            return {"status": "no_data"}

        latencies = [m["latency_ms"] for m in recent]
        sorted_latencies = sorted(latencies)
        n = len(sorted_latencies)

        actual_p95 = sorted_latencies[int(n * 0.95)]
        actual_p99 = sorted_latencies[int(n * 0.99)]

        success_count = sum(1 for m in recent if m["success"])
        availability = success_count / n

        return {
            "endpoint": endpoint,
            "status": "breach" if actual_p95 > effective_p95 else "healthy",
            "actual_p95_ms": actual_p95,
            "effective_p95_ms": effective_p95,
            "actual_p99_ms": actual_p99,
            "effective_p99_ms": effective_p99,
            "availability": availability,
            "target_availability": slo.target_availability,
            "sample_count": n,
        }

    def create_slo(
        self,
        endpoint: str,
        target_p95_ms: float,
        target_p99_ms: float,
        target_availability: float = 0.99,
    ) -> SLODefinition:
        """创建SLO定义"""
        slo = SLODefinition(
            endpoint=endpoint,
            target_p95_ms=target_p95_ms,
            target_p99_ms=target_p99_ms,
            target_availability=target_availability,
        )
        self._slos[endpoint] = slo
        return slo

    def get_statistics(self) -> dict:
        """获取引擎统计"""
        return {
            "baselines_learned": len(self._baselines),
            "slos_defined": len(self._slos),
            "endpoints_monitored": len(self._metrics_history),
            "total_metrics_recorded": sum(len(h) for h in self._metrics_history.values()),
        }
