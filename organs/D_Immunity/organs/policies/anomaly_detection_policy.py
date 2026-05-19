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
# Anomaly Detection Policy ≡ Module
# 内涵 ≝ {Anomaly, Detection, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AnomalyDetectionPolicy)}
# 功能 ⊢ {Anomaly_Detection, Detection_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Statistical anomaly detection using z-score on metrics.
import math
import threading
import time
from collections import deque

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict


class AnomalyDetectionPolicy:
    """Z-score based anomaly detection on numeric metrics.

    Maintains a sliding window of observations per metric key.
    When a new value deviates by more than ``z_threshold`` standard
    deviations from the window mean, the policy returns DENY.

    Parameters
    ----------
    window_size : int
        Number of recent observations to keep.
    z_threshold : float
        Z-score threshold for anomaly flagging (default 3.0).
    min_samples : int
        Minimum observations before anomaly detection activates.
    """

    def __init__(
        self,
        window_size: int = 100,
        z_threshold: float = 3.0,
        min_samples: int = 10,
    ) -> None:
        if window_size < 2:
            raise ValueError("window_size must be >= 2")
        if z_threshold <= 0:
            raise ValueError("z_threshold must be positive")
        self._window_size = window_size
        self._z_threshold = z_threshold
        self._min_samples = max(2, min_samples)
        # metric_key → deque of (timestamp, value)
        self._windows: dict[str, deque[tuple[float, float]]] = {}
        self._lock = threading.Lock()

    def _get_or_create_window(self, key: str) -> deque[tuple[float, float]]:
        # Atomic compare-and-swap: setdefault returns existing value if key
        # is present, otherwise inserts and returns the new deque.  This
        # eliminates the TOCTOU window between the membership check and the
        # dictionary write that existed when the two operations were split.
        return self._windows.setdefault(key, deque(maxlen=self._window_size))

    def record(self, key: str, value: float, ts: float | None = None) -> None:
        """Record an observation for *key* (for pre-population)."""
        t = ts or time.monotonic()
        with self._lock:
            self._get_or_create_window(key).append((t, value))

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate whether a metric value is anomalous.

        context keys:
            metric_key : str — name of the metric
            value : float — observed value
        """
        key: str = context.get("metric_key", "")
        value: float = context.get("value", 0.0)
        now = time.monotonic()

        with self._lock:
            window = self._get_or_create_window(key)
            values = [v for _, v in window]

            # Add current observation
            window.append((now, value))

            if len(values) < self._min_samples:
                return PolicyResult(
                    verdict=PolicyVerdict.ALLOW,
                    policy_name="AnomalyDetectionPolicy",
                    reason=f"Insufficient data for {key!r} ({len(values)}/{self._min_samples} samples)",
                    metadata={"metric_key": key, "samples": len(values)},
                )

            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / len(values)
            stddev = math.sqrt(variance) if variance > 0 else 0.0

        if stddev == 0:
            return PolicyResult(
                verdict=PolicyVerdict.ALLOW,
                policy_name="AnomalyDetectionPolicy",
                reason=f"Zero variance for {key!r} — no anomaly possible",
                metadata={"metric_key": key, "mean": mean, "stddev": 0.0},
            )

        z_score = abs(value - mean) / stddev

        if z_score > self._z_threshold:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="AnomalyDetectionPolicy",
                reason=f"Anomaly detected for {key!r}: z={z_score:.2f} (threshold={self._z_threshold})",
                metadata={
                    "metric_key": key,
                    "value": value,
                    "mean": round(mean, 4),
                    "stddev": round(stddev, 4),
                    "z_score": round(z_score, 4),
                },
            )

        verdict = PolicyVerdict.WARN if z_score > self._z_threshold * 0.7 else PolicyVerdict.ALLOW
        return PolicyResult(
            verdict=verdict,
            policy_name="AnomalyDetectionPolicy",
            reason=f"Metric {key!r} within bounds: z={z_score:.2f}",
            metadata={
                "metric_key": key,
                "value": value,
                "mean": round(mean, 4),
                "stddev": round(stddev, 4),
                "z_score": round(z_score, 4),
            },
        )

    def get_stats(self, key: str) -> dict | None:
        """Return current statistics for *key*."""
        with self._lock:
            window = self._windows.get(key)
            if window is None or len(window) == 0:
                return None
            values = [v for _, v in window]
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        return {
            "count": len(values),
            "mean": round(mean, 4),
            "stddev": round(math.sqrt(variance), 4),
            "min": min(values),
            "max": max(values),
        }
