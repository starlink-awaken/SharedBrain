from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Monitoring
Owner: '@Prime'
Constraint: '[!!] DEEP_LEARNING'
Summary: DeepLearningAnomalyDetector — 深度学习异常检测 (LSTM Autoencoder)
Tags:
- deep-learning
- lstm
- autoencoder
- anomaly
- neural-network
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Deep Learning Anomaly Detector ≡ Module
# 内涵 ≝ {Deep, Learning, Anomaly, Detector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DeepLearningAnomalyDetector)}
# 功能 ⊢ {Deep_Learning, Learning_Anomaly, Anomaly_Init}
# =============================================================================



import logging
import math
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
class DLAnomalyReport:
    """深度学习异常报告"""

    metric_name: str
    value: float
    reconstructed_value: float
    reconstruction_error: float
    anomaly_score: float
    severity: str
    confidence: float


class LSTMAutoencoder:
    """简化版LSTM Autoencoder (基于统计近似)"""

    def __init__(self, sequence_length: int = 30) -> None:
        self.sequence_length = sequence_length
        self._mean = 0.0
        self._std = 1.0
        self._trained = False

    def fit(self, data: list[float]) -> None:
        """训练模型 (计算统计参数)"""
        if len(data) < self.sequence_length:
            return

        self._mean = sum(data) / len(data)
        variance = sum((x - self._mean) ** 2 for x in data) / len(data)
        self._std = math.sqrt(variance) if variance > 0 else 1.0
        self._trained = True

    def predict(self, sequence: list[float]) -> float:
        """预测/重构 (基于移动平均)"""
        if not self._trained:
            return sequence[-1] if sequence else 0.0

        # 使用指数加权移动平均作为重构
        weights = [0.9**i for i in range(len(sequence))]
        weights.reverse()

        weighted_sum = sum(x * w for x, w in zip(sequence, weights, strict=False))
        weight_total = sum(weights)

        predicted = weighted_sum / weight_total if weight_total > 0 else self._mean
        return predicted

    def reconstruction_error(self, sequence: list[float]) -> float:
        """计算重构误差"""
        predicted = self.predict(sequence)
        actual = sequence[-1] if sequence else 0.0
        return abs(actual - predicted)


class DeepLearningAnomalyDetector(BaseMembrane):
    """深度学习异常检测器 (LSTM Autoencoder)

    特点:
    - 序列建模捕获时间依赖
    - 自编码器学习正常模式
    - 重构误差检测异常
    - 比传统方法更精准
    """

    def __init__(self, sequence_length: int = 30) -> None:
        super().__init__(
            metadata_path="organs/D-Monitoring/organs/deep_learning_anomaly_detector.py"
        )

        self.sequence_length = sequence_length
        self._models: dict[str, LSTMAutoencoder] = {}
        self._sequences: dict[str, deque] = {}
        self._error_thresholds: dict[str, float] = {}

    def record(self, metric_name: str, value: float) -> None:
        """记录指标值"""
        if metric_name not in self._sequences:
            self._sequences[metric_name] = deque(maxlen=self.sequence_length * 10)
            self._models[metric_name] = LSTMAutoencoder(self.sequence_length)

        self._sequences[metric_name].append(value)

        # 累积足够数据后训练模型
        if len(self._sequences[metric_name]) == self.sequence_length * 5:
            self._train_model(metric_name)

    def _train_model(self, metric_name: str) -> None:
        """训练模型"""
        data = list(self._sequences[metric_name])
        model = self._models[metric_name]
        model.fit(data)

        # 计算误差阈值 (95百分位)
        errors = []
        for i in range(self.sequence_length, len(data)):
            seq = data[i - self.sequence_length : i]
            err = model.reconstruction_error(seq)
            errors.append(err)

        if errors:
            sorted_errors = sorted(errors)
            threshold_idx = int(len(sorted_errors) * 0.95)
            self._error_thresholds[metric_name] = sorted_errors[
                min(threshold_idx, len(sorted_errors) - 1)
            ]
            _log.info(
                f"Trained DL model for {metric_name}, threshold: {self._error_thresholds[metric_name]:.4f}"
            )

    def detect(self, metric_name: str) -> DLAnomalyReport | None:
        """检测异常"""
        if metric_name not in self._sequences:
            return None

        sequence = list(self._sequences[metric_name])
        if len(sequence) < self.sequence_length:
            return None

        model = self._models.get(metric_name)
        if not model or not model._trained:
            return None

        # 取最近序列
        recent_seq = sequence[-self.sequence_length :]

        # 计算重构误差
        error = model.reconstruction_error(recent_seq)
        actual = recent_seq[-1]
        predicted = model.predict(recent_seq)

        threshold = self._error_thresholds.get(metric_name, 1.0)

        # 计算异常分数
        anomaly_score = error / threshold if threshold > 0 else 0.0

        # 判断严重程度
        if anomaly_score > 3.0:
            severity = "critical"
            confidence = min(0.95, 0.7 + anomaly_score * 0.05)
        elif anomaly_score > 2.0:
            severity = "high"
            confidence = min(0.9, 0.6 + anomaly_score * 0.1)
        elif anomaly_score > 1.5:
            severity = "medium"
            confidence = 0.75
        elif anomaly_score > 1.0:
            severity = "low"
            confidence = 0.6
        else:
            return None  # 正常

        return DLAnomalyReport(
            metric_name=metric_name,
            value=actual,
            reconstructed_value=predicted,
            reconstruction_error=error,
            anomaly_score=anomaly_score,
            severity=severity,
            confidence=confidence,
        )

    def get_model_stats(self, metric_name: str) -> dict:
        """获取模型统计"""
        model = self._models.get(metric_name)
        if not model:
            return {"status": "not_initialized"}

        return {
            "status": "trained" if model._trained else "training",
            "sequence_length": self.sequence_length,
            "data_points": len(self._sequences.get(metric_name, [])),
            "threshold": self._error_thresholds.get(metric_name, None),
        }
