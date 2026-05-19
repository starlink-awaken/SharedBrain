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
# Llm Retry ≡ Module
# 内涵 ≝ {Llm, Retry}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LlmRetry)}
# 功能 ⊢ {Llm_Retry, Init_Llm, Validate_Retry}
# =============================================================================

"""LLM API retry strategy with exponential backoff and jitter.

---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L3
domain: D-Immunity
---

Implements ADR-017: retry 3 times with 2→4→8s base delays + ±20% jitter.
Prevents cascade failures under rate limits by distributing retry load.
"""


import functools
import logging
import random
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

logger = logging.getLogger(__name__)

P = ParamSpec("P")
R = TypeVar("R")

_DEFAULT_RETRYABLE: tuple[type[Exception], ...] = (
    ConnectionError,
    TimeoutError,
    OSError,
)


class ExponentialBackoff:
    """Retry with exponential backoff and jitter for LLM API calls.

    Implements a decorator and functional wrapper that retries callable
    objects on transient failures using exponentially increasing delays
    with random jitter to avoid thundering-herd problems.

    Example::

        @ExponentialBackoff(max_retries=3, base_delay=2.0)
        def call_llm(prompt: str) -> str:
            return openai_client.complete(prompt)

    Args:
        max_retries: Maximum number of retry attempts after the first failure.
        base_delay: Base sleep duration in seconds for the first retry.
        max_delay: Hard cap on sleep duration regardless of exponent.
        jitter_factor: Fractional jitter applied symmetrically (0.2 = ±20%).
        retryable_exceptions: Tuple of exception types that trigger a retry.
    """

    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 2.0,
        max_delay: float = 60.0,
        jitter_factor: float = 0.2,
        retryable_exceptions: tuple[type[Exception], ...] = _DEFAULT_RETRYABLE,
    ) -> None:
        super().__init__()
        self.max_retries: int = max_retries
        self.base_delay: float = base_delay
        self.max_delay: float = max_delay
        self.jitter_factor: float = jitter_factor
        self.retryable_exceptions: tuple[type[Exception], ...] = retryable_exceptions

    def delay_for(self, attempt: int) -> float:
        """Compute sleep duration for a given attempt index (0-indexed).

        Uses exponential growth: ``base_delay * 2^attempt``, capped at
        ``max_delay``, then adds symmetric jitter.

        Args:
            attempt: Zero-indexed attempt number (0 = first retry).

        Returns:
            Non-negative float seconds to sleep before the next attempt.
        """
        base: float = self.base_delay * (2**attempt)
        capped: float = min(base, self.max_delay)
        jitter_ratio: float = random.uniform(-1.0, 1.0)
        jitter: float = capped * self.jitter_factor * jitter_ratio
        delay: float = capped + jitter
        return delay if delay >= 0.0 else 0.0

    def __call__(self, fn: Callable[P, R]) -> Callable[P, R]:
        """Decorator: wrap *fn* with exponential backoff retry logic."""

        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_exc: Exception | None = None
            for attempt in range(self.max_retries + 1):
                try:
                    return fn(*args, **kwargs)
                except self.retryable_exceptions as exc:
                    last_exc = exc
                    if attempt < self.max_retries:
                        delay = self.delay_for(attempt)
                        logger.warning(
                            "LLM call failed (attempt %d/%d): %s — retrying in %.2fs",
                            attempt + 1,
                            self.max_retries,
                            exc,
                            delay,
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            "LLM call failed after %d retries: %s",
                            self.max_retries,
                            exc,
                        )
            raise RuntimeError(f"LLM call failed after {self.max_retries} retries") from last_exc

        return wrapper


def with_llm_retry(
    fn: Callable[[], R],
    max_retries: int = 3,
    base_delay: float = 2.0,
) -> R:
    """Functional wrapper: call *fn* with exponential backoff retry.

    Args:
        fn: Zero-argument callable to invoke with retry.
        max_retries: Maximum number of retry attempts.
        base_delay: Base sleep duration in seconds.

    Returns:
        The return value of *fn* on success.

    Raises:
        RuntimeError: After *max_retries* consecutive retryable failures.
    """
    backoff = ExponentialBackoff(max_retries=max_retries, base_delay=base_delay)
    return backoff(fn)()
