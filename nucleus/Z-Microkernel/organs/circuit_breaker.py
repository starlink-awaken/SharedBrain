from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Circuit Breaker ≡ Module
# 内涵 ≝ {Circuit, Breaker}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CircuitBreaker)}
# 功能 ⊢ {Circuit_Breaker, Init_Circuit, Validate_Breaker}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import enum
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "CircuitBreaker requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


logger = logging.getLogger(__name__)


class CircuitState(enum.Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitOpenError(Exception):
    """Raised when a call is attempted while the circuit is open."""


@dataclass
class CircuitConfig:
    failure_threshold: int = 5
    recovery_timeout: float = 30.0
    half_open_max_calls: int = 1
    success_threshold: int = 2


class CircuitBreaker(BaseMembrane):
    """Circuit breaker with CLOSED → OPEN → HALF_OPEN → CLOSED state machine."""

    def __init__(
        self,
        name: str,
        config: CircuitConfig | None = None,
        metadata_path: str = "circuit_breaker",
    ) -> None:
        super().__init__(metadata_path=metadata_path)
        self.name = name
        self.config = config or CircuitConfig()
        self._state = CircuitState.CLOSED
        self._failure_count: int = 0
        self._success_count: int = 0
        self._half_open_calls: int = 0
        self._last_failure_time: float = 0.0
        self._total_successes: int = 0
        self._total_failures: int = 0
        self._state_history: list[dict] = [
            {"state": CircuitState.CLOSED.value, "timestamp": time.time()}
        ]

    def _transition(self, new_state: CircuitState) -> None:
        if new_state != self._state:
            logger.info(
                "Circuit %s: %s → %s", self.name, self._state.value, new_state.value
            )
            self._state = new_state
            self._state_history.append(
                {"state": new_state.value, "timestamp": time.time()}
            )

    def _maybe_transition_to_half_open(self) -> None:
        if self._state == CircuitState.OPEN:
            elapsed = time.time() - self._last_failure_time
            if elapsed >= self.config.recovery_timeout:
                self._transition(CircuitState.HALF_OPEN)
                self._half_open_calls = 0
                self._success_count = 0

    def call(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        self._maybe_transition_to_half_open()

        if self._state == CircuitState.OPEN:
            raise CircuitOpenError(
                f"Circuit {self.name!r} is OPEN — calls rejected"
            )

        if (
            self._state == CircuitState.HALF_OPEN
            and self._half_open_calls >= self.config.half_open_max_calls
        ):
            raise CircuitOpenError(
                f"Circuit {self.name!r} HALF_OPEN call limit reached"
            )

        if self._state == CircuitState.HALF_OPEN:
            self._half_open_calls += 1

        try:
            result = func(*args, **kwargs)
        except Exception:
            self.record_failure()
            raise
        else:
            self.record_success()
            return result

    def record_success(self) -> None:
        self._total_successes += 1
        if self._state == CircuitState.HALF_OPEN:
            self._success_count += 1
            if self._success_count >= self.config.success_threshold:
                self._failure_count = 0
                self._success_count = 0
                self._half_open_calls = 0
                self._transition(CircuitState.CLOSED)
        elif self._state == CircuitState.CLOSED:
            self._failure_count = 0

    def record_failure(self) -> None:
        self._total_failures += 1
        self._last_failure_time = time.time()
        if self._state == CircuitState.HALF_OPEN:
            self._transition(CircuitState.OPEN)
            self._half_open_calls = 0
            self._success_count = 0
        elif self._state == CircuitState.CLOSED:
            self._failure_count += 1
            if self._failure_count >= self.config.failure_threshold:
                self._transition(CircuitState.OPEN)

    def get_state(self) -> CircuitState:
        self._maybe_transition_to_half_open()
        return self._state

    def reset(self) -> None:
        self._failure_count = 0
        self._success_count = 0
        self._half_open_calls = 0
        self._transition(CircuitState.CLOSED)
        logger.info("Circuit %s reset", self.name)

    def get_metrics(self) -> dict:
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            "total_successes": self._total_successes,
            "total_failures": self._total_failures,
            "state_history": list(self._state_history),
        }

    def force_open(self) -> None:
        self._transition(CircuitState.OPEN)
        self._last_failure_time = time.time()

    def force_close(self) -> None:
        self._failure_count = 0
        self._success_count = 0
        self._half_open_calls = 0
        self._transition(CircuitState.CLOSED)
