from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] AI_PREDICTION'
Summary: AIPredictiveCleanup — AI驱动的预测性清理，提前识别即将过期的数据
Tags:
- ai
- predictive
- cleanup
- ml
- forecasting
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ai Predictive Cleanup ≡ Module
# 内涵 ≝ {Ai, Predictive, Cleanup}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AiPredictiveCleanup)}
# 功能 ⊢ {Ai_Predictive, Predictive_Cleanup, Cleanup_Init}
# =============================================================================



import logging
import time
from collections import deque
from dataclasses import dataclass

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


_log = logging.getLogger(__name__)


@dataclass
class DataLifecyclePrediction:
    """数据生命周期预测"""

    data_id: str
    current_ttl: float
    predicted_expiry: float
    confidence: float
    access_trend: str  # "increasing", "decreasing", "stable"
    recommended_action: str  # "extend", "compress", "archive", "delete"
    reason: str


class AIPredictiveCleanup(BaseMembrane):
    """AI驱动的预测性清理

    核心能力:
    - 基于访问模式预测数据生命周期
    - 提前识别即将过期的数据
    - 智能建议数据保留策略
    - 自动调整TTL
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/ai_predictive_cleanup.py")

        # 访问历史窗口 (保留最近30天)
        self._access_history: dict[str, deque] = {}
        self._prediction_cache: dict[str, DataLifecyclePrediction] = {}

        # 预测模型参数
        self._decay_factor = 0.95  # 指数衰减因子
        self._min_confidence = 0.75

    def record_access(self, data_id: str, timestamp: float | None = None) -> None:
        """记录数据访问"""
        if data_id not in self._access_history:
            self._access_history[data_id] = deque(maxlen=1000)

        self._access_history[data_id].append(timestamp or time.time())

    def predict_lifecycle(self, data_id: str, current_ttl: float) -> DataLifecyclePrediction:
        """预测数据生命周期"""
        history = self._access_history.get(data_id, deque())

        if len(history) < 5:
            # 数据不足，保守策略
            return DataLifecyclePrediction(
                data_id=data_id,
                current_ttl=current_ttl,
                predicted_expiry=time.time() + current_ttl,
                confidence=0.5,
                access_trend="unknown",
                recommended_action="keep",
                reason="Insufficient access history",
            )

        # 计算访问频率趋势
        now = time.time()
        access_times = list(history)

        # 分段计算访问频率
        recent_window = now - 86400 * 7  # 最近7天
        older_window = now - 86400 * 30  # 最近30天

        recent_access = sum(1 for t in access_times if t > recent_window)
        older_access = sum(1 for t in access_times if t > older_window)

        # 判断趋势
        if recent_access > older_access * 0.5:
            trend = "increasing"
            trend_factor = 1.5
        elif recent_access < older_access * 0.2:
            trend = "decreasing"
            trend_factor = 0.5
        else:
            trend = "stable"
            trend_factor = 1.0

        # 预测剩余生命周期
        avg_interval = (access_times[-1] - access_times[0]) / max(len(access_times) - 1, 1)

        # 基于趋势调整预测
        predicted_remaining = avg_interval * 10 * trend_factor
        confidence = min(len(history) / 100, 0.95)

        # 决策建议
        if trend == "increasing" and confidence > self._min_confidence:
            action = "extend"
            reason = f"High access frequency ({recent_access}/7days), recommend extending TTL"
        elif trend == "decreasing" and confidence > self._min_confidence:
            action = "compress"
            reason = f"Low access frequency ({recent_access}/7days), recommend early cleanup"
        elif confidence < self._min_confidence:
            action = "keep"
            reason = "Low confidence prediction, keep current policy"
        else:
            action = "archive"
            reason = "Stable access pattern, recommend tiered archiving"

        prediction = DataLifecyclePrediction(
            data_id=data_id,
            current_ttl=current_ttl,
            predicted_expiry=now + predicted_remaining,
            confidence=confidence,
            access_trend=trend,
            recommended_action=action,
            reason=reason,
        )

        self._prediction_cache[data_id] = prediction
        return prediction

    def get_proactive_cleanup_list(self, threshold_days: int = 7) -> list[DataLifecyclePrediction]:
        """获取主动清理列表 (预测将在threshold_days内过期的数据)"""
        now = time.time()
        threshold_time = now + (threshold_days * 86400)

        proactive_list = []
        for _data_id, prediction in self._prediction_cache.items():
            if prediction.predicted_expiry < threshold_time:
                if prediction.confidence > self._min_confidence:
                    proactive_list.append(prediction)

        return sorted(proactive_list, key=lambda x: x.predicted_expiry)

    def get_statistics(self) -> dict:
        """获取统计信息"""
        return {
            "tracked_data_items": len(self._access_history),
            "prediction_cache_size": len(self._prediction_cache),
            "avg_confidence": sum(p.confidence for p in self._prediction_cache.values())
            / max(len(self._prediction_cache), 1),
        }
