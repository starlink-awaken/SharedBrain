# ---
# domain: nucleus
# layer: interface
# status: active
# ---
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class IRateLimiter(Protocol):
    """Rate limiter interface for A2A message delivery.

    Implemented by ``organs.D_Immunity.organs.persistent_rate_limiter.PersistentRateLimiter``.
    The nucleus tier depends on this interface only — organs wire the concrete implementation
    at startup via dependency injection (TD-023).
    """

    def check_limit(
        self,
        source: str,
        target: str,
        eu_budget: float = 1.0,
    ) -> tuple[bool, dict]:
        """Check whether the message is within rate limits.

        Args:
            source:    Sending agent identifier.
            target:    Receiving agent identifier.
            eu_budget: Energy-unit cost of the message.

        Returns:
            ``(allowed, info)`` — ``allowed`` is True when the message may
            proceed; ``info`` contains diagnostic details including
            ``reason`` and ``retry_after`` when ``allowed`` is False.
        """
        ...
