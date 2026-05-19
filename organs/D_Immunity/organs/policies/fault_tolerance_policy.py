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
# Fault Tolerance Policy ≡ Module
# 内涵 ≝ {Fault, Tolerance, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FaultTolerancePolicy)}
# 功能 ⊢ {Fault_Tolerance, Tolerance_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Fault-tolerance policy: validates fault-tolerance settings on document changes.
import logging
import threading

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Event subscription — only import when the bus is available.
# ---------------------------------------------------------------------------

_SUBSCRIBED = False


def _subscribe() -> None:
    global _SUBSCRIBED
    if _SUBSCRIBED:
        return
    try:
        from nucleus.Z_Microkernel.organs.event_bus import BosEvent, EventBus, EventType

        event_bus = EventBus()

        def _on_before_update(event: BosEvent) -> None:
            policy = FaultTolerancePolicy()
            result = policy.evaluate(event.payload or {})
            if result.denied:
                _log.warning(
                    "[FaultTolerancePolicy] DENY before_update %s: %s",
                    event.payload,
                    result.reason,
                )

        def _on_after_update(event: BosEvent) -> None:
            policy = FaultTolerancePolicy()
            result = policy.enforce(event.payload or {})
            if result.denied:
                _log.error(
                    "[FaultTolerancePolicy] DENY after_update %s: %s",
                    event.payload,
                    result.reason,
                )

        event_bus.subscribe(EventType.DOC_BEFORE_UPDATE, _on_before_update)
        event_bus.subscribe(EventType.DOC_AFTER_UPDATE, _on_after_update)
        _log.info("[FaultTolerancePolicy] Subscribed to DOC_BEFORE_UPDATE and DOC_AFTER_UPDATE")
        _SUBSCRIBED = True
    except (ImportError, AttributeError, RuntimeError) as e:
        _log.debug("[FaultTolerancePolicy] Could not subscribe to event bus: %s", e)


# Trigger subscription eagerly on import.
_subscribe()


class FaultTolerancePolicy:
    """Validate and enforce fault-tolerance settings on document changes.

    This policy monitors ``DOC_BEFORE_UPDATE`` and ``DOC_AFTER_UPDATE`` events.
    On ``DOC_BEFORE_UPDATE`` it validates the incoming change does not weaken
    fault-tolerance configuration (e.g. retry limits, circuit-breaker thresholds,
    redundancy settings).  On ``DOC_AFTER_UPDATE`` it verifies the persisted
    document meets resilience requirements.

    Parameters
    ----------
    min_retries : int
        Minimum number of retry attempts allowed (default 1).
    max_retries : int
        Maximum number of retry attempts allowed (default 5).
    circuit_breaker_threshold : int
        Maximum consecutive failures before circuit opens (default 3).
    redundancy_required : bool
        Whether redundancy/checksum fields must be present (default True).
    """

    DEFAULT_MIN_RETRIES = 1
    DEFAULT_MAX_RETRIES = 5
    DEFAULT_CB_THRESHOLD = 3

    def __init__(
        self,
        min_retries: int = DEFAULT_MIN_RETRIES,
        max_retries: int = DEFAULT_MAX_RETRIES,
        circuit_breaker_threshold: int = DEFAULT_CB_THRESHOLD,
        redundancy_required: bool = True,
    ) -> None:
        if min_retries < 0:
            raise ValueError("min_retries must be non-negative")
        if max_retries < min_retries:
            raise ValueError("max_retries must be >= min_retries")
        if circuit_breaker_threshold < 1:
            raise ValueError("circuit_breaker_threshold must be >= 1")

        self._min_retries = min_retries
        self._max_retries = max_retries
        self._cb_threshold = circuit_breaker_threshold
        self._redundancy_required = redundancy_required
        self._lock = threading.Lock()

    # -------------------------------------------------------------------------
    # Public API — mirrors other policies
    # -------------------------------------------------------------------------

    def evaluate(self, context: dict) -> PolicyResult:
        """Validate fault-tolerance fields in *context* before a change is applied.

        context keys:
            retries          : int — retry count to validate
            circuit_breaker  : int — consecutive-failure threshold
            redundancy       : bool — whether redundancy is enabled
            doc_id           : str — optional document identifier
        """
        retries: int = context.get("retries", self.DEFAULT_MIN_RETRIES)
        cb_threshold: int = context.get("circuit_breaker", self.DEFAULT_CB_THRESHOLD)
        redundancy: bool = context.get("redundancy", False)
        doc_id: str = context.get("doc_id", "")

        if retries < self._min_retries:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="FaultTolerancePolicy",
                reason=f"Retries {retries} below minimum {self._min_retries}",
                metadata={"doc_id": doc_id, "retries": retries, "min_retries": self._min_retries},
            )

        if retries > self._max_retries:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="FaultTolerancePolicy",
                reason=f"Retries {retries} exceed maximum {self._max_retries}",
                metadata={"doc_id": doc_id, "retries": retries, "max_retries": self._max_retries},
            )

        if cb_threshold < self._cb_threshold:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="FaultTolerancePolicy",
                reason=f"Circuit-breaker threshold {cb_threshold} below minimum {self._cb_threshold}",
                metadata={
                    "doc_id": doc_id,
                    "circuit_breaker": cb_threshold,
                    "min_threshold": self._cb_threshold,
                },
            )

        if self._redundancy_required and not redundancy:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="FaultTolerancePolicy",
                reason="Redundancy required but disabled",
                metadata={"doc_id": doc_id, "redundancy": redundancy},
            )

        if retries > self._max_retries * 0.8:
            return PolicyResult(
                verdict=PolicyVerdict.WARN,
                policy_name="FaultTolerancePolicy",
                reason=f"Retries {retries} near maximum {self._max_retries}",
                metadata={"doc_id": doc_id, "retries": retries, "max_retries": self._max_retries},
            )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="FaultTolerancePolicy",
            reason="Fault-tolerance settings within policy bounds",
            metadata={
                "doc_id": doc_id,
                "retries": retries,
                "circuit_breaker": cb_threshold,
                "redundancy": redundancy,
            },
        )

    def enforce(self, context: dict) -> PolicyResult:
        """Verify a document after update satisfies fault-tolerance requirements.

        This is called after ``DOC_AFTER_UPDATE``.  It re-evaluates the
        persisted state to confirm the change did not drift out of compliance.

        context keys: same as ``evaluate``.
        """
        return self.evaluate(context)
