import logging
import os
import sys
import threading

_log = logging.getLogger(__name__)


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ M0_Monitor
# 内涵 ≝ {ConservationCheck, BalanceReporting, RatioWarning}
# 外延 ≝ {g | g ∈ D-Economy ∧ governs(g, M0)}
# 功能 ⊢ {CheckConservation, GetBalance, WarnRatio}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: D-Economy/rules/metabolic_law_v1.md
Layer: L3
Constraint: "[!!] M0_CONSERVATION_AXIOM"
Summary: 'Economic Governor — Monitors M0 (total EU in circulation).
  Checks nectar/EU conservation ratio and warns when ratio > 0.70.
  Provides system balance snapshot and circuit-breaker advisory.'
Tags:
- governor
- economy
- conservation
- m0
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

# ── Optional EnergyLedger ─────────────────────────────────────────────────────
try:
    from organs.D_Economy.organs.energy_ledger import EnergyLedger as _EnergyLedger

    _ledger: _EnergyLedger | None = _EnergyLedger()
except (ImportError, OSError, RuntimeError, AttributeError) as e:
    _log.debug("EnergyLedger unavailable: %s", e)
    _ledger = None


# ─────────────────────────────────────────────────────────────────────────────

# Conservation ceiling
CONSERVATION_RATIO_MAX: float = 0.70


class EconomicGovernor(BaseMembrane if BaseMembrane is not object else object):
    """Monitors M0 (total EU in circulation) and conservation ratio.

    Responsibilities:
    - ``check_conservation`` — returns True when ratio is safe (<= 0.70)
    - ``get_system_balance`` — snapshot of current EU, nectar, and ratio
    - Warns when ratio > 0.70 (soft circuit-breaker advisory)
    """

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="D-Economy/organs/economic_governor.py")  # type: ignore[call-arg]

        self._lock = threading.Lock()
        self._warnings_issued: int = 0

    # ── Public API ────────────────────────────────────────────────────────────

    def check_conservation(self, session_nectar: float, session_eu: float) -> bool:
        """Check whether the session nectar/EU ratio respects the conservation law.

        Args:
            session_nectar: Total Nectar distributed this session (EU units).
            session_eu:     Total EU consumed this session.

        Returns:
            True  — ratio is within the safe ceiling (≤ 0.70).
            False — ratio exceeds the ceiling; the caller should pause rewards.
        """
        if session_eu <= 0:
            # No EU consumed — trivially conserved (nothing to distribute against)
            return True

        ratio = session_nectar / session_eu
        ok = ratio <= CONSERVATION_RATIO_MAX

        if not ok:
            with self._lock:
                self._warnings_issued += 1
            self._warn(session_nectar, session_eu, ratio)

        return ok

    def get_system_balance(self) -> dict:
        """Return a snapshot of the system's current energy state.

        Returns:
            dict with keys:
                total_eu      – total EU remaining in ledger (float)
                total_nectar  – cumulative nectar issued (float, from DB if available)
                ratio         – nectar / eu_issued  (float, -1.0 if indeterminate)
                warning       – True if ratio > 0.70
                warnings_issued – count of conservation warnings this session
        """
        total_eu = self._get_ledger_balance()
        total_nectar = self._get_total_nectar_issued()

        # Compute ratio against total eu ever injected (genesis + any additions)
        total_injected = self._get_total_eu_injected()
        if total_injected > 0:
            ratio = total_nectar / total_injected
        else:
            ratio = -1.0

        with self._lock:
            warnings = self._warnings_issued

        return {
            "total_eu": total_eu,
            "total_nectar": total_nectar,
            "ratio": ratio,
            "warning": ratio > CONSERVATION_RATIO_MAX if ratio >= 0 else False,
            "warnings_issued": warnings,
        }

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _get_ledger_balance(self) -> float:
        """Return the current EU balance from the ledger DB."""
        if _ledger is None:
            return 0.0
        try:
            return _ledger.get_balance()
        except (AttributeError, RuntimeError) as e:
            _log.debug("get_balance failed: %s", e)
            return 0.0

    def _get_total_nectar_issued(self) -> float:
        """Sum all NECTAR_REWARD entries from the ledger DB."""
        if _ledger is None:
            return 0.0
        try:
            from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider

            conn = PersistenceProvider.get_connection(_ledger.db_path)
            try:
                row = conn.execute(
                    "SELECT COALESCE(SUM(amount), 0) FROM eu_ledger WHERE operation = 'NECTAR_REWARD'"
                ).fetchone()
                return float(row[0]) if row else 0.0
            finally:
                conn.close()
        except (ImportError, OSError, sqlite3.Error, AttributeError) as e:
            _log.debug("get_total_nectar_issued failed: %s", e)
            return 0.0

    def _get_total_eu_injected(self) -> float:
        """Sum all positive (injection/deposit) entries from the ledger DB."""
        if _ledger is None:
            return 0.0
        try:
            from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider

            conn = PersistenceProvider.get_connection(_ledger.db_path)
            try:
                row = conn.execute(
                    "SELECT COALESCE(SUM(amount), 0) FROM eu_ledger WHERE amount > 0"
                ).fetchone()
                return float(row[0]) if row else 0.0
            finally:
                conn.close()
        except (ImportError, OSError, sqlite3.Error, AttributeError) as e:
            _log.debug("get_total_eu_injected failed: %s", e)
            return 0.0

    def _warn(self, nectar: float, eu: float, ratio: float) -> None:
        """Emit a conservation warning to stdout."""
        print(
            f"⚠️  [EconomicGovernor] Conservation breach: "
            f"nectar={nectar:.2f} EU, consumed={eu:.2f} EU, "
            f"ratio={ratio:.3f} > {CONSERVATION_RATIO_MAX:.2f}. "
            f"Pause reward distribution until ratio recovers."
        )

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True


# Global singleton
Governor = EconomicGovernor()
