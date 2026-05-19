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
# Secret Rotation Policy ≡ Module
# 内涵 ≝ {Secret, Rotation, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SecretRotationPolicy)}
# 功能 ⊢ {Secret_Rotation, Rotation_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Key age tracking with rotation alerts.
import threading
import time

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict


class SecretRotationPolicy:
    """Track secret/key ages and alert when rotation is overdue.

    Parameters
    ----------
    max_age_seconds : float
        Maximum age of a secret before rotation is required.
    warn_threshold : float
        Fraction of max_age at which a warning is issued (default 0.8).
    """

    def __init__(
        self,
        max_age_seconds: float = 86400 * 90,  # 90 days
        warn_threshold: float = 0.8,
    ) -> None:
        if max_age_seconds <= 0:
            raise ValueError("max_age_seconds must be positive")
        self._max_age = max_age_seconds
        self._warn_at = max_age_seconds * warn_threshold
        # secret_name → (created_timestamp, last_rotated_timestamp)
        self._secrets: dict[str, tuple[float, float]] = {}
        self._lock = threading.Lock()

    def register_secret(self, name: str, created_at: float | None = None) -> None:
        """Register a new secret with its creation time."""
        ts = created_at if created_at is not None else time.time()
        with self._lock:
            self._secrets[name] = (ts, ts)

    def rotate_secret(self, name: str) -> bool:
        """Record a rotation event for *name*. Returns False if unknown."""
        now = time.time()
        with self._lock:
            entry = self._secrets.get(name)
            if entry is None:
                return False
            self._secrets[name] = (entry[0], now)
            return True

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate secret rotation status.

        context keys:
            secret_name : str — name of the secret to check
        """
        name: str = context.get("secret_name", "")
        now = time.time()

        with self._lock:
            entry = self._secrets.get(name)

        if entry is None:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="SecretRotationPolicy",
                reason=f"Unknown secret: {name!r}",
                metadata={"secret_name": name},
            )

        _created, last_rotated = entry
        age = now - last_rotated
        age_days = age / 86400

        if age > self._max_age:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="SecretRotationPolicy",
                reason=f"Secret {name!r} overdue for rotation ({age_days:.1f} days, max {self._max_age / 86400:.0f})",
                metadata={"secret_name": name, "age_days": age_days},
            )

        if age > self._warn_at:
            return PolicyResult(
                verdict=PolicyVerdict.WARN,
                policy_name="SecretRotationPolicy",
                reason=f"Secret {name!r} approaching rotation deadline ({age_days:.1f} days)",
                metadata={"secret_name": name, "age_days": age_days},
            )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="SecretRotationPolicy",
            reason=f"Secret {name!r} is fresh ({age_days:.1f} days old)",
            metadata={"secret_name": name, "age_days": age_days},
        )
