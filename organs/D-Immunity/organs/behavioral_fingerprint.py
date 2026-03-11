"""
---
domain: D-Immunity
layer: organ
status: active
version: 1.0.0
owner: '@Engineer'
authority: AGENTS.md
summary: 'BehavioralFingerprintEngine: Welford online baseline + Z-score anomaly detection + metabolic freeze'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# BehavioralFingerprintEngine ≡ Runtime_Behavioral_Defense
# 内涵 ≝ {Fingerprint, Anomaly, Freeze}
# 外延 ≝ {e | e ∈ D-Immunity ∧ monitors(e, AgentBehavior)}
# 功能 ⊢ {TrackCallRate, DetectAnomaly, TriggerFreeze}
# =============================================================================
from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass, field
from math import sqrt

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BaseMembrane import with graceful fallback
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Spore.init.base_membrane import BaseMembrane
    except ImportError:
        class BaseMembrane:
            """Fallback stub when BaseMembrane is unavailable."""

            def __init__(self, metadata_path: str = "") -> None:
                pass

            def validate_internal_state(self) -> bool:
                return True


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WARMUP_SAMPLES: int = 10
WINDOW_SECONDS: int = 60
Z_SCORE_THRESHOLD: float = 3.0
ANOMALY_STRIKES_TO_FREEZE: int = 3
CROSS_DOMAIN_RATIO_THRESHOLD: float = 0.8


# ---------------------------------------------------------------------------
# AgentFingerprint dataclass
# ---------------------------------------------------------------------------
@dataclass
class AgentFingerprint:
    """Per-agent behavioral fingerprint."""

    agent_id: str
    call_history: list[float] = field(default_factory=list)  # timestamps (last 1000)
    mean_rate: float = 0.0          # rolling mean calls/minute
    stddev_rate: float = 0.0        # rolling stddev calls/minute
    sample_count: int = 0           # total Welford samples seen
    last_updated: float = field(default_factory=time.time)
    anomaly_strikes: int = 0        # consecutive anomalous windows
    is_frozen: bool = False
    # Cross-domain tracking
    total_calls: int = 0
    cross_domain_calls: int = 0


# ---------------------------------------------------------------------------
# BehavioralFingerprintEngine
# ---------------------------------------------------------------------------
class BehavioralFingerprintEngine(BaseMembrane):
    """Runtime behavioral fingerprinting with Welford online Z-score anomaly detection.

    Tracks per-agent call rates, builds a statistical baseline during warmup,
    then raises anomaly strikes when the call rate deviates beyond Z_SCORE_THRESHOLD.
    After ANOMALY_STRIKES_TO_FREEZE consecutive anomalous windows the agent is frozen
    via ImmunityGuard.
    """

    # Class-level constants (accessible on instances and in tests)
    WARMUP_SAMPLES = WARMUP_SAMPLES
    WINDOW_SECONDS = WINDOW_SECONDS
    Z_SCORE_THRESHOLD = Z_SCORE_THRESHOLD
    ANOMALY_STRIKES_TO_FREEZE = ANOMALY_STRIKES_TO_FREEZE
    CROSS_DOMAIN_RATIO_THRESHOLD = CROSS_DOMAIN_RATIO_THRESHOLD

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/behavioral_fingerprint.py")
        self._fingerprints: dict[str, AgentFingerprint] = {}
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update(
        self,
        agent_id: str,
        operation: str,
        is_cross_domain: bool = False,
    ) -> str:
        """Update fingerprint for an agent and return the behavioral status.

        Returns:
            'LEARNING' — still in warmup period
            'OK'       — normal operation
            'ANOMALY'  — Z-score exceeded threshold (strike recorded)
            'FROZEN'   — agent has been metabolically frozen
        """
        now = time.time()
        need_freeze = False

        with self._lock:
            fp = self._fingerprints.setdefault(agent_id, AgentFingerprint(agent_id=agent_id))

            # Already frozen — short-circuit
            if fp.is_frozen:
                return "FROZEN"

            # Record call
            fp.call_history.append(now)
            fp.total_calls += 1
            if is_cross_domain:
                fp.cross_domain_calls += 1

            # Trim history to last 1000 entries
            if len(fp.call_history) > 1000:
                fp.call_history = fp.call_history[-1000:]

            fp.last_updated = now

            # Compute current window rate (calls per minute in last WINDOW_SECONDS)
            cutoff = now - self.WINDOW_SECONDS
            window_calls = sum(1 for t in fp.call_history if t >= cutoff)
            current_rate = window_calls / (self.WINDOW_SECONDS / 60.0)  # calls/min

            # --- Warmup phase ---
            if fp.sample_count < self.WARMUP_SAMPLES:
                self._update_baseline(fp, current_rate)
                return "LEARNING"

            # --- Scoring phase: compute Z BEFORE updating baseline ---
            z = self._compute_z_score_for(fp, current_rate)
            self._update_baseline(fp, current_rate)

            if abs(z) > self.Z_SCORE_THRESHOLD:
                fp.anomaly_strikes += 1
                _log.warning(
                    "Anomaly detected for agent %s: z=%.2f strikes=%d",
                    agent_id, z, fp.anomaly_strikes,
                )
                if fp.anomaly_strikes >= self.ANOMALY_STRIKES_TO_FREEZE:
                    need_freeze = True
            else:
                # Normal window — reset consecutive strike counter
                fp.anomaly_strikes = 0

        # ----------------------------------------------------------------
        # Outside the lock: call trigger_freeze to avoid deadlock
        # (trigger_freeze re-acquires self._lock internally)
        # ----------------------------------------------------------------
        if need_freeze:
            self.trigger_freeze(agent_id)
            return "FROZEN"

        # Read final state without holding lock (use separate variable for mypy)
        post_fp: AgentFingerprint | None = self._fingerprints.get(agent_id)
        if post_fp is None:
            return "OK"
        if post_fp.is_frozen:
            return "FROZEN"
        if post_fp.anomaly_strikes > 0:
            return "ANOMALY"
        return "OK"

    def get_fingerprint(self, agent_id: str) -> AgentFingerprint | None:
        """Return fingerprint for an agent, or None if not tracked."""
        with self._lock:
            return self._fingerprints.get(agent_id)

    def _compute_z_score(self, agent_id: str) -> float:
        """Compute Z-score for the current window rate vs historical baseline."""
        with self._lock:
            fp: AgentFingerprint | None = self._fingerprints.get(agent_id)
            if fp is None:
                return 0.0
            now = time.time()
            cutoff = now - self.WINDOW_SECONDS
            window_calls = sum(1 for t in fp.call_history if t >= cutoff)
            current_rate = window_calls / (self.WINDOW_SECONDS / 60.0)
            return self._compute_z_score_for(fp, current_rate)

    def trigger_freeze(self, agent_id: str, reason: str = "behavioral_anomaly") -> bool:
        """Attempt to freeze the agent via ImmunityGuard.

        Returns True if freeze was successfully applied, False otherwise.
        Caller must NOT hold self._lock when calling this method.
        """
        try:
            from organs.D_Immunity.organs.immunity_guard import ImmunityGuard
            guard = ImmunityGuard()
            guard._freeze_agent(agent_id, reason=reason)
        except (ImportError, Exception) as exc:
            _log.warning("trigger_freeze: could not freeze %s via ImmunityGuard: %s", agent_id, exc)

        # Always mark in-memory regardless of ImmunityGuard success
        with self._lock:
            fp = self._fingerprints.get(agent_id)
            if fp is not None:
                fp.is_frozen = True
                _log.info("Agent %s frozen: %s", agent_id, reason)
                return True
        return False

    def unfreeze(self, agent_id: str) -> bool:
        """Lift freeze and reset strike counter for an agent."""
        with self._lock:
            fp = self._fingerprints.get(agent_id)
            if fp is None:
                return False
            fp.is_frozen = False
            fp.anomaly_strikes = 0
            _log.info("Agent %s unfrozen", agent_id)
            return True

    def get_status(self) -> dict[str, dict[str, float | int | bool | str]]:
        """Return status snapshot for all tracked agents.

        Returns:
            {agent_id: {state, mean_rate, stddev_rate, strikes, is_frozen,
                        cross_domain_ratio}}
        """
        with self._lock:
            result: dict[str, dict[str, float | int | bool | str]] = {}
            for agent_id, fp in self._fingerprints.items():
                if fp.is_frozen:
                    state = "FROZEN"
                elif fp.sample_count < self.WARMUP_SAMPLES:
                    state = "LEARNING"
                elif fp.anomaly_strikes > 0:
                    state = "ANOMALY"
                else:
                    state = "OK"

                cross_ratio = (
                    fp.cross_domain_calls / fp.total_calls
                    if fp.total_calls > 0
                    else 0.0
                )

                result[agent_id] = {
                    "state": state,
                    "mean_rate": round(fp.mean_rate, 4),
                    "stddev_rate": round(fp.stddev_rate, 4),
                    "strikes": fp.anomaly_strikes,
                    "is_frozen": fp.is_frozen,
                    "sample_count": fp.sample_count,
                    "cross_domain_ratio": round(cross_ratio, 4),
                }
            return result

    def validate_internal_state(self) -> bool:
        return True

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _compute_z_score_for(fp: AgentFingerprint, current_rate: float) -> float:
        """Return Z-score for *current_rate* relative to fp's baseline."""
        if fp.stddev_rate == 0.0:
            # No variance yet — can't compute meaningful Z-score
            return 0.0
        return (current_rate - fp.mean_rate) / fp.stddev_rate

    @staticmethod
    def _update_baseline(fp: AgentFingerprint, current_rate: float) -> None:
        """Update Welford's online mean/stddev with *current_rate*."""
        n = fp.sample_count + 1
        delta = current_rate - fp.mean_rate
        fp.mean_rate += delta / n
        delta2 = current_rate - fp.mean_rate
        fp.stddev_rate = sqrt(
            (fp.stddev_rate ** 2 * (n - 1) + delta * delta2) / n
        )
        fp.sample_count = n


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
_BFE_INSTANCE: BehavioralFingerprintEngine | None = None
_BFE_LOCK = threading.Lock()


def get_fingerprint_engine() -> BehavioralFingerprintEngine:
    """Return the module-level singleton BehavioralFingerprintEngine."""
    global _BFE_INSTANCE
    if _BFE_INSTANCE is None:
        with _BFE_LOCK:
            if _BFE_INSTANCE is None:
                _BFE_INSTANCE = BehavioralFingerprintEngine()
    return _BFE_INSTANCE
