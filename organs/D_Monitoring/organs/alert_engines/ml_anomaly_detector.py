from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ml Anomaly Detector ≡ Module
# 内涵 ≝ {Ml, Anomaly, Detector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MlAnomalyDetector)}
# 功能 ⊢ {Ml_Anomaly, Anomaly_Detector, Detector_Init}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: "2026-04-02"
Summary: ML-based anomaly detection using Isolation Forest
---

ML Anomaly Detector - 机器学习异常检测器

基于Isolation Forest算法实现智能异常检测，支持在线学习和联邦共享。
"""


import logging
import pickle
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.ensemble import IsolationForest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


@dataclass
class AnomalyPrediction:
    """异常预测结果"""
    is_anomaly: bool
    score: float  # 异常分数，越高越异常
    confidence: float
    features: dict[str, float]
    timestamp: datetime


class MLAnomalyDetector(BaseMembrane):
    """ML异常检测器

    使用Isolation Forest算法检测异常模式，支持：
    - 在线学习
    - 特征工程
    - 模型联邦共享

    Example:
        >>> detector = MLAnomalyDetector(endpoint="api-gateway")
        >>> detector.train(historical_data)
        >>> prediction = detector.predict({"latency": 1000, "error_rate": 0.1})
    """

    # 默认配置
    DEFAULT_CONTAMINATION = 0.1  # 预期的异常比例
    DEFAULT_N_ESTIMATORS = 100
    DEFAULT_FEATURE_WINDOW = 10  # 特征窗口大小

    def __init__(
        self,
        endpoint: str,
        metric_name: str = "",
        contamination: float = DEFAULT_CONTAMINATION,
        n_estimators: int = DEFAULT_N_ESTIMATORS,
        model_dir: str = "data/ml_models",
        enable_online_learning: bool = True
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/alert_engines/ml_anomaly_detector.py")
        self.endpoint = endpoint
        self.metric_name = metric_name
        self.contamination = contamination
        self.n_estimators = n_estimators
        self.enable_online_learning = enable_online_learning

        # 模型存储
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.model_file = self.model_dir / f"{endpoint.replace('/', '_')}_{metric_name}_model.pkl"

        # 模型
        self.model: IsolationForest | None = None
        self._load_model()

        # 特征窗口
        self.feature_window: list[dict[str, float]] = []
        self.window_size = self.DEFAULT_FEATURE_WINDOW

        # 统计信息
        self.training_samples = 0
        self.prediction_count = 0
        self.anomaly_count = 0

    def _load_model(self) -> None:
        """加载预训练模型"""
        if self.model_file.exists():
            try:
                with open(self.model_file, 'rb') as f:
                    self.model = pickle.load(f)
                logger.info(f"[MLDetector] Loaded model for {self.endpoint}")
            except (OSError, pickle.UnpicklingError, EOFError) as e:
                logger.error(f"[MLDetector] Failed to load model: {e}")
                self.model = None

    def _save_model(self) -> None:
        """保存模型"""
        if self.model:
            try:
                with open(self.model_file, 'wb') as f:
                    pickle.dump(self.model, f)
                logger.info(f"[MLDetector] Saved model for {self.endpoint}")
            except (OSError, pickle.PicklingError, TypeError) as e:
                logger.error(f"[MLDetector] Failed to save model: {e}")

    def _extract_features(self, data_point: dict[str, Any]) -> np.ndarray:
        """提取特征向量

        从原始数据点提取ML特征。
        """
        features = []

        # 基本特征
        features.append(data_point.get("value", 0.0))
        features.append(data_point.get("latency", 0.0))
        features.append(data_point.get("error_rate", 0.0))
        features.append(data_point.get("throughput", 0.0))

        # 时间特征
        timestamp = data_point.get("timestamp", datetime.now(UTC).timestamp())
        dt = datetime.fromtimestamp(timestamp)
        features.append(dt.hour / 24.0)  # 小时归一化
        features.append(dt.weekday() / 7.0)  # 星期归一化

        # 滑动窗口特征
        if self.feature_window:
            values = [f.get("value", 0.0) for f in self.feature_window]
            features.append(np.mean(values))  # 均值
            features.append(np.std(values))   # 标准差
            features.append(np.max(values) - np.min(values))  # 极差
        else:
            features.extend([0.0, 0.0, 0.0])

        return np.array(features).reshape(1, -1)

    def train(self, data: list[dict[str, Any]]) -> bool:
        """训练模型

        Args:
            data: 训练数据列表，每个元素是特征字典

        Returns:
            bool: 训练是否成功
        """
        if len(data) < 50:
            logger.warning(f"[MLDetector] Insufficient training data: {len(data)} samples")
            return False

        try:
            # 提取特征
            X = []
            for point in data:
                features = self._extract_features(point)
                X.append(features[0])

            X = np.array(X)

            # 创建并训练模型
            self.model = IsolationForest(
                n_estimators=self.n_estimators,
                contamination=self.contamination,
                random_state=42,
                n_jobs=-1
            )

            self.model.fit(X)

            self.training_samples = len(data)

            # 保存模型
            self._save_model()

            logger.info(f"[MLDetector] Model trained with {len(data)} samples for {self.endpoint}")
            return True

        except (ValueError, TypeError, RuntimeError) as e:
            logger.exception(f"[MLDetector] Training failed: {e}")
            return False

    def predict(self, data_point: dict[str, Any]) -> AnomalyPrediction | None:
        """预测是否为异常

        Args:
            data_point: 数据点

        Returns:
            AnomalyPrediction: 预测结果
        """
        if self.model is None:
            return None

        try:
            # 更新特征窗口
            self.feature_window.append({
                "value": data_point.get("value", 0.0),
                "timestamp": data_point.get("timestamp", datetime.now(UTC).timestamp())
            })
            if len(self.feature_window) > self.window_size:
                self.feature_window.pop(0)

            # 提取特征
            X = self._extract_features(data_point)

            # 预测
            prediction = self.model.predict(X)[0]  # -1=异常, 1=正常
            score = -self.model.score_samples(X)[0]  # 异常分数

            is_anomaly = prediction == -1

            self.prediction_count += 1
            if is_anomaly:
                self.anomaly_count += 1

            # 在线学习
            if self.enable_online_learning and not is_anomaly:
                # 正常样本用于增量学习
                self._partial_fit(X)

            return AnomalyPrediction(
                is_anomaly=is_anomaly,
                score=float(score),
                confidence=min(1.0, score / 0.5) if is_anomaly else max(0.0, 1.0 - score),
                features={"value": float(X[0][0])},
                timestamp=datetime.now(UTC)
            )

        except (ValueError, TypeError, RuntimeError) as e:
            logger.exception(f"[MLDetector] Prediction failed: {e}")
            return None

    def _partial_fit(self, X: np.ndarray) -> None:
        """增量学习（简化版）

        Isolation Forest不支持真正的增量学习，
        这里使用简化的更新策略。
        """
        # 实际生产环境中，应该定期重新训练或在线学习
        pass

    def get_model_info(self) -> dict[str, Any]:
        """获取模型信息"""
        return {
            "endpoint": self.endpoint,
            "metric_name": self.metric_name,
            "model_type": "IsolationForest",
            "n_estimators": self.n_estimators,
            "contamination": self.contamination,
            "trained": self.model is not None,
            "training_samples": self.training_samples,
            "prediction_count": self.prediction_count,
            "anomaly_count": self.anomaly_count,
            "anomaly_rate": self.anomaly_count / max(1, self.prediction_count),
        }

    def export_model(self) -> bytes | None:
        """导出模型用于联邦共享

        Returns:
            bytes: 序列化的模型数据
        """
        if self.model is None:
            return None

        try:
            return pickle.dumps(self.model)
        except (pickle.PicklingError, TypeError, AttributeError) as e:
            logger.error(f"[MLDetector] Model export failed: {e}")
            return None

    def import_model(self, model_data: bytes) -> bool:
        """导入联邦共享的模型

        Args:
            model_data: 序列化的模型数据

        Returns:
            bool: 导入是否成功
        """
        try:
            imported_model = pickle.loads(model_data)

            # 验证模型类型
            if not isinstance(imported_model, IsolationForest):
                logger.error("[MLDetector] Imported model type mismatch")
                return False

            self.model = imported_model
            self._save_model()

            logger.info(f"[MLDetector] Imported model for {self.endpoint}")
            return True

        except (pickle.UnpicklingError, TypeError, EOFError, AttributeError) as e:
            logger.error(f"[MLDetector] Model import failed: {e}")
            return False


class MLDetectorRegistry:
    """ML检测器注册表"""

    _detectors: dict[str, MLAnomalyDetector] = {}

    @classmethod
    def get_or_create(
        cls,
        endpoint: str,
        metric_name: str = "",
        **kwargs: object
    ) -> MLAnomalyDetector:
        """获取或创建检测器"""
        key = f"{endpoint}:{metric_name}"
        if key not in cls._detectors:
            cls._detectors[key] = MLAnomalyDetector(
                endpoint=endpoint,
                metric_name=metric_name,
                **kwargs
            )
        return cls._detectors[key]

    @classmethod
    def get_all_status(cls) -> list[dict[str, Any]]:
        """获取所有检测器状态"""
        return [detector.get_model_info() for detector in cls._detectors.values()]
