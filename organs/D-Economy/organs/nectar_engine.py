"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import math
import os
import sys
import threading

_log = logging.getLogger(__name__)

from nucleus.interfaces.swarm import INectarEngine, TaskResult

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Reward_Calculator
# 内涵 ≝ {NectarFormula, ConservationConstraint, EnergyDeposit}
# 外延 ≝ {n | n ∈ D-Economy ∧ rewards(n, Workers)}
# 功能 ⊢ {CalculateNectar, DistributeReward, TrackConservation}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] NECTAR_CONSERVATION_AXIOM"
Summary: 'Nectar Engine — Five-factor reward formula with conservation constraint.
  Nectar = min(Base×Q×C×T×U, budget×0.5). Session nectar ≤ session_eu×0.70.
  Zero reward if quality < 0.3 or eu_consumed > budget×2.'
Tags:
- nectar
- reward
- economy
- swarm
---
"""

# ── sys.path injection ────────────────────────────────────────────────────────
try:
    _project_root = os.environ.get("BOS_ROOT")
    if not _project_root:
        _current = os.path.dirname(os.path.abspath(__file__))
        while _current != "/":
            if os.path.exists(os.path.join(_current, "nucleus")) and os.path.exists(
                os.path.join(_current, "organs")
            ):
                _project_root = _current
                break
            _current = os.path.dirname(_current)
    if _project_root and _project_root not in sys.path:
        sys.path.insert(0, _project_root)
except OSError:
    pass

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

_UNSET = object()

# ── EnergyLedger (optional — graceful degradation) ────────────────────────────
try:
    from organs.D_Economy.organs.energy_ledger import EnergyLedger as _EnergyLedger
except (ImportError, OSError, RuntimeError, AttributeError) as e:
    _log.debug("EnergyLedger unavailable: %s", e)
    _EnergyLedger = None  # type: ignore[assignment,misc]
_ledger: _EnergyLedger | None | object = _UNSET

# ── QualityJudge (optional) ───────────────────────────────────────────────────
try:
    from organs.D_Economy.organs.quality_judge import QualityJudge as _QualityJudge
except (ImportError, OSError, RuntimeError, AttributeError) as e:
    _log.debug("QualityJudge unavailable: %s", e)
    _QualityJudge = None  # type: ignore[assignment,misc]
_judge: _QualityJudge | None | object = _UNSET

# ── NectarMarket + UtilityScorer (optional — graceful degradation) ────────────
try:
    from .nectar_market import NectarMarket as _NectarMarket
    from .utility_scorer import UtilityScorer as _UtilityScorer
except ImportError:
    _NectarMarket = None  # type: ignore[assignment,misc]
    _UtilityScorer = None  # type: ignore[assignment,misc]
_market: _NectarMarket | None | object = _UNSET
_scorer: _UtilityScorer | None | object = _UNSET


def _get_ledger() -> _EnergyLedger | None:
    global _ledger
    if _ledger is _UNSET:
        if _EnergyLedger is None:
            _ledger = None
        else:
            try:
                _ledger = _EnergyLedger()
            except (OSError, RuntimeError, AttributeError) as e:
                _log.debug("EnergyLedger unavailable: %s", e)
                _ledger = None
    return None if _ledger is _UNSET else _ledger


def _get_judge() -> _QualityJudge | None:
    global _judge
    if _judge is _UNSET:
        if _QualityJudge is None:
            _judge = None
        else:
            try:
                _judge = _QualityJudge()
            except (OSError, RuntimeError, AttributeError) as e:
                _log.debug("QualityJudge unavailable: %s", e)
                _judge = None
    return None if _judge is _UNSET else _judge


def _get_market() -> _NectarMarket | None:
    global _market
    if _market is _UNSET:
        if _NectarMarket is None:
            _market = None
        else:
            try:
                _market = _NectarMarket()
            except (OSError, RuntimeError, AttributeError) as e:
                _log.debug("NectarMarket unavailable: %s", e)
                _market = None
    return None if _market is _UNSET else _market


def _get_scorer() -> _UtilityScorer | None:
    global _scorer
    if _scorer is _UNSET:
        if _UtilityScorer is None:
            _scorer = None
        else:
            try:
                _scorer = _UtilityScorer()
            except (OSError, RuntimeError, AttributeError) as e:
                _log.debug("UtilityScorer unavailable: %s", e)
                _scorer = None
    return None if _scorer is _UNSET else _scorer


# ─────────────────────────────────────────────────────────────────────────────


class NectarEngine(
    INectarEngine,
    BaseMembrane if BaseMembrane is not object else object,  # type: ignore[misc]
):
    """Five-factor Nectar reward engine implementing INectarEngine.

    Formula::

        Base = task_budget × 0.25
        Q    = quality_score ∈ [0, 1.5]          (capped at 1.5)
        C    = min(log₂(1 + depth × tokens/1000) + 1,  3.0)
        T    = timeliness ∈ [0.5, 1.2]
        U    = min(1.0 / max(eu_consumed / eu_budget, 0.5),  1.2)
        Nectar = min(Base × Q × C × T × U,  budget × 0.5)

    Conservation: total session nectar ≤ total_eu_consumed × 0.70
    """

    # Conservation ratio ceiling
    CONSERVATION_RATIO: float = 0.70

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="D-Economy/organs/nectar_engine.py")  # type: ignore[call-arg]

        self._lock = threading.Lock()
        self._session_nectar: float = 0.0
        self._session_eu: float = 0.0

    # ── INectarEngine ─────────────────────────────────────────────────────────

    # ── Five-factor formula (simple weighted sum) ─────────────────────────────

    def calculate_reward_factors(
        self,
        intent_quality: float,
        experience_coherence: float,
        utility_delivered: float,
        efficiency_ratio: float,
        innovation_bonus: float = 0.0,
    ) -> float:
        """Calculate Nectar reward using the five-factor weighted-sum formula.

        Formula::

            Nectar = (IQ × W1 + EC × W2 + UD × W3 + ER × W4) × SCALE
                     + min(innovation_bonus, 0.5) × SCALE

        Weights (from SOUL spec): W1=0.30, W2=0.25, W3=0.30, W4=0.15, Σ=1.0
        SCALE = 100.0 → max 100 Nectar from base factors + up to 50 bonus.

        Args:
            intent_quality:         Quality of intent served              [0.0–1.0].
            experience_coherence:   Consistency of agent behaviour        [0.0–1.0].
            utility_delivered:      Actual value delivered                [0.0–1.0].
            efficiency_ratio:       EU used / EU budgeted                 [0.0–1.0].
            innovation_bonus:       Bonus for novel / creative solutions  [0.0–0.5].

        Returns:
            Nectar reward rounded to 2 dp.

        Raises:
            ValueError: If any core factor is outside [0.0, 1.0].
        """
        for name, val in (
            ("intent_quality", intent_quality),
            ("experience_coherence", experience_coherence),
            ("utility_delivered", utility_delivered),
            ("efficiency_ratio", efficiency_ratio),
        ):
            if not 0.0 <= val <= 1.0:
                raise ValueError(f"{name} must be in [0.0, 1.0], got {val}")

        # Use dynamic weights from NectarMarket if available; fall back to hardcoded spec
        market = _get_market()
        if market is not None:
            W1, W2, W3, W4 = market.adjust_weights(domain="", utilization=0.5)
            SCALE = market.scale
        else:
            W1, W2, W3, W4 = 0.30, 0.25, 0.30, 0.15  # weights from SOUL spec
            SCALE = 100.0  # max Nectar per transaction

        base = (
            intent_quality * W1
            + experience_coherence * W2
            + utility_delivered * W3
            + efficiency_ratio * W4
        )
        reward = base * SCALE + min(innovation_bonus, 0.5) * SCALE
        return round(reward, 2)

    # ── Complex formula (task-result based) ──────────────────────────────────

    def calculate_reward_from_result(self, result: TaskResult, task_budget: float) -> float:
        """Alias for backward compatibility.

        .. deprecated::
            Prefer :meth:`calculate_reward` with explicit TaskResult and budget.
        """
        return self.calculate_reward(result, task_budget)

    def calculate_reward(self, result: TaskResult, task_budget: float) -> float:
        """Compute Nectar reward for a completed task using multi-factor model.

        Args:
            result:      Completed TaskResult.
            task_budget: Original EU budget for this task.

        Returns:
            Nectar reward ≥ 0.0.
        """
        # ── Quality gate ─────────────────────────────────────────────────────
        q_raw = result.quality_score
        judge = _get_judge()
        if q_raw <= 0.0 and judge is not None:
            # Re-score if quality wasn't set
            try:
                q_raw = judge.judge(result, eu_budget=12.0)
            except (AttributeError, RuntimeError, ValueError) as e:
                _log.debug("QualityJudge.judge failed: %s", e)
                q_raw = 0.0

        # Zero-reward guards
        if q_raw < 0.3:
            return 0.0
        if task_budget > 0 and result.eu_consumed > task_budget * 2.0:
            return 0.0

        # ── Factor Q ─────────────────────────────────────────────────────────
        Q = min(q_raw * 1.5, 1.5)  # scale + cap at 1.5 for excellent work

        # ── Factor C (complexity) ─────────────────────────────────────────────
        tokens = len((result.output or "").split())  # rough token proxy
        depth = 1  # default depth
        C = min(math.log2(1.0 + depth * tokens / 1000.0) + 1.0, 3.0)

        # ── Factor T (timeliness) ─────────────────────────────────────────────
        eu_budget = task_budget
        if eu_budget > 0 and result.eu_consumed > eu_budget:
            overage = result.eu_consumed / eu_budget
            T = max(0.5, 1.0 - (overage - 1.0) * 0.5)
        else:
            T = 1.0
        T = max(0.5, min(1.2, T))

        # ── Factor U (efficiency) ─────────────────────────────────────────────
        if eu_budget > 0:
            ratio = max(result.eu_consumed / eu_budget, 0.5)
            U = min(1.0 / ratio, 1.2)
        else:
            U = 1.0

        # ── Base ─────────────────────────────────────────────────────────────
        Base = task_budget * 0.25

        raw_nectar = Base * Q * C * T * U
        budget_cap = task_budget * 0.5

        nectar = min(raw_nectar, budget_cap)
        nectar = max(0.0, nectar)

        # ── Conservation constraint ───────────────────────────────────────────
        with self._lock:
            projected_total = self._session_nectar + nectar
            if self._session_eu > 0:
                ceiling = self._session_eu * self.CONSERVATION_RATIO
                if projected_total > ceiling:
                    nectar = max(0.0, ceiling - self._session_nectar)

            # Record toward session totals (EU side tracks separately)
            self._session_eu += result.eu_consumed

        return nectar

    def distribute(self, worker_id: str, nectar: float) -> None:
        """Credit Nectar to a worker's ledger account.

        Args:
            worker_id: Recipient worker identifier.
            nectar:    Amount of Nectar (EU) to credit.

        Raises:
            ValueError: If nectar < 0.
        """
        if nectar < 0:
            raise ValueError(f"nectar must be ≥ 0, got {nectar}")
        if nectar == 0.0:
            return

        with self._lock:
            self._session_nectar += nectar

        # ── Deposit into EnergyLedger ─────────────────────────────────────────
        if _get_ledger() is not None:
            try:
                self._ledger_deposit(worker_id, nectar)
            except (OSError, RuntimeError, AttributeError) as exc:
                _log.debug(
                    "⚠️ [NectarEngine] Ledger deposit failed for %s: %s",
                    worker_id,
                    exc,
                    exc_info=True,
                )

    # ── Session metrics ───────────────────────────────────────────────────────

    @property
    def session_nectar(self) -> float:
        """Total Nectar distributed this session."""
        with self._lock:
            return self._session_nectar

    @property
    def session_eu(self) -> float:
        """Total EU consumed across all judged tasks this session."""
        with self._lock:
            return self._session_eu

    @property
    def conservation_ratio(self) -> float:
        """Current nectar/EU ratio for this session."""
        with self._lock:
            if self._session_eu <= 0:
                return 0.0
            return self._session_nectar / self._session_eu

    def reset_session(self) -> None:
        """Reset session accumulators (e.g., at session boundary)."""
        with self._lock:
            self._session_nectar = 0.0
            self._session_eu = 0.0

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _ledger_deposit(self, worker_id: str, amount: float) -> None:
        """Write a deposit entry to the EnergyLedger SQLite DB.

        Uses the same DB connection pattern as EnergyLedger._handle_consume
        but inserts a positive amount (reward / income transaction).
        """
        ledger = _get_ledger()
        if ledger is None:
            return
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
                PersistenceProvider,
            )

            conn = PersistenceProvider.get_connection(ledger.db_path)
            try:
                with conn:
                    row = conn.execute(
                        "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
                    ).fetchone()
                    current = row["balance_after"] if row else 0.0
                    new_balance = current + amount
                    conn.execute(
                        "INSERT INTO eu_ledger "
                        "(agent_id, operation, amount, balance_after, memo) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            worker_id,
                            "NECTAR_REWARD",
                            amount,
                            new_balance,
                            f"Nectar distribution to {worker_id}",
                        ),
                    )
            finally:
                conn.close()
        except (OSError, RuntimeError, AttributeError) as exc:
            _log.debug("⚠️ [NectarEngine] _ledger_deposit error: %s", exc, exc_info=True)

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return self._session_nectar >= 0.0 and self._session_eu >= 0.0


_NECTAR_SINGLETON: NectarEngine | None = None


def get_nectar_engine() -> NectarEngine:
    global _NECTAR_SINGLETON
    if _NECTAR_SINGLETON is None:
        _NECTAR_SINGLETON = NectarEngine()
    return _NECTAR_SINGLETON


class _NectarProxy(BaseMembrane):
    def __getattr__(self, name: str) -> object:
        return getattr(get_nectar_engine(), name)


# Backward-compatible lazy singleton proxy.
Nectar = _NectarProxy()
