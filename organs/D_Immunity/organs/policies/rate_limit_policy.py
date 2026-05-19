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
# Rate Limit Policy ≡ Module
# 内涵 ≝ {Rate, Limit, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RateLimitPolicy)}
# 功能 ⊢ {Rate_Limit, Limit_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Token-bucket rate limiter policy with real counters.
import threading
import time
from dataclasses import dataclass

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict


@dataclass
class _Bucket:
    """Per-key token bucket."""

    tokens: float
    last_refill: float
    request_count: int = 0


class RateLimitPolicy:
    """Token-bucket rate limiter.

    Parameters
    ----------
    rate : float
        Tokens added per second.
    capacity : int
        Maximum tokens in a bucket.
    """

    def __init__(self, rate: float = 10.0, capacity: int = 100) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._rate = rate
        self._capacity = capacity
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()

    def _refill(self, bucket: _Bucket, now: float) -> None:
        elapsed = now - bucket.last_refill
        bucket.tokens = min(self._capacity, bucket.tokens + elapsed * self._rate)
        bucket.last_refill = now

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate rate limit for a request.

        context keys:
            client_id : str — identifier for the requester
            tokens_required : int — tokens to consume (default 1)
        """
        client_id: str = context.get("client_id", "anonymous")
        tokens_required: int = context.get("tokens_required", 1)
        now = time.monotonic()

        with self._lock:
            bucket = self._buckets.get(client_id)
            if bucket is None:
                bucket = _Bucket(tokens=float(self._capacity), last_refill=now)
                self._buckets[client_id] = bucket

            self._refill(bucket, now)
            bucket.request_count += 1

            if bucket.tokens >= tokens_required:
                bucket.tokens -= tokens_required
                return PolicyResult(
                    verdict=PolicyVerdict.ALLOW,
                    policy_name="RateLimitPolicy",
                    reason=f"Allowed: {bucket.tokens:.1f}/{self._capacity} tokens remaining",
                    metadata={"client_id": client_id, "remaining": bucket.tokens},
                )
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="RateLimitPolicy",
                reason=f"Rate limit exceeded for '{client_id}': {bucket.tokens:.1f}/{self._capacity} tokens available, {tokens_required} required",
                metadata={"client_id": client_id, "remaining": bucket.tokens},
            )

    def get_bucket_info(self, client_id: str) -> dict | None:
        """Return current bucket state for *client_id*, or ``None``."""
        with self._lock:
            b = self._buckets.get(client_id)
            if b is None:
                return None
            self._refill(b, time.monotonic())
            return {"tokens": b.tokens, "capacity": self._capacity, "requests": b.request_count}
