"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import os
import sqlite3
import sys
import threading
import time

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
Authority: organs/D-Economy/AGENTS.md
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

_UNSET = object()

# ── Optional EnergyLedger ─────────────────────────────────────────────────────
try:
    from organs.D_Economy.organs.energy_ledger import EnergyLedger as _EnergyLedger
except (ImportError, OSError, RuntimeError, AttributeError) as e:
    _log.debug("EnergyLedger unavailable: %s", e)
    _EnergyLedger = None  # type: ignore[assignment,misc]

_ledger: _EnergyLedger | None | object = _UNSET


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

        # ── Observability: operation counters ────────────────────────────────
        self._metrics: dict = {
            "operations": 0,
            "errors": 0,
            "last_ts": 0.0,
            "conservation_checks": 0,
            "conservation_breaches": 0,
        }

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
                self._metrics["conservation_breaches"] += 1
            self._warn(session_nectar, session_eu, ratio)

        with self._lock:
            self._metrics["conservation_checks"] += 1
            self._metrics["operations"] += 1
            self._metrics["last_ts"] = time.time()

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
        ledger = _get_ledger()
        if ledger is None:
            return 0.0
        try:
            return ledger.get_balance()
        except (AttributeError, RuntimeError) as e:
            _log.debug("get_balance failed: %s", e)
            return 0.0

    def _get_total_nectar_issued(self) -> float:
        """Sum all NECTAR_REWARD entries from the ledger DB."""
        ledger = _get_ledger()
        if ledger is None:
            return 0.0
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
                PersistenceProvider,
            )

            conn = PersistenceProvider.get_connection(ledger.db_path)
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
        ledger = _get_ledger()
        if ledger is None:
            return 0.0
        try:
            from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
                PersistenceProvider,
            )

            conn = PersistenceProvider.get_connection(ledger.db_path)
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
        _log.warning("⚠️  [EconomicGovernor] Conservation breach: "
            "nectar=%s EU, consumed=%s EU, "
            "ratio=%s > %s. "
            "Pause reward distribution until ratio recovers.", nectar, eu, ratio, CONSERVATION_RATIO_MAX)

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True

    # ── Observability: health_check / describe / heartbeat / accept ───────────

    def health_check(self) -> dict:
        """Return a synchronous health snapshot of the governor.

        Returns a dict with:
            - ``status``: ``"healthy"`` | ``"degraded"``
            - ``warnings_issued``: conservation warnings raised this session
            - ``ledger_available``: whether the EnergyLedger is reachable
            - ``metrics``: operation counters
            - ``bos_uri``: canonical BOS-URI for routing
        """
        ledger = _get_ledger()
        ledger_ok = ledger is not None
        balance: float = 0.0
        if ledger_ok:
            try:
                balance = ledger.get_balance()
            except (sqlite3.Error, OSError, ValueError) as exc:
                _log.debug("health_check: ledger.get_balance failed: %s", exc)
                ledger_ok = False

        with self._lock:
            warnings = self._warnings_issued
            metrics_snapshot = dict(self._metrics)

        return {
            "status": "healthy" if ledger_ok else "degraded",
            "ledger_available": ledger_ok,
            "ledger_balance": balance,
            "warnings_issued": warnings,
            "conservation_ratio_max": CONSERVATION_RATIO_MAX,
            "metrics": metrics_snapshot,
            "bos_uri": "bos://D-Economy/governor",
        }

    def describe(self) -> dict:
        """Return capability and identity descriptor for this governor.

        Follows the B-OS organ describe() contract used by the microkernel
        for service-mesh self-discovery.
        """
        return {
            "name": "EconomicGovernor",
            "version": "1.0.0",
            "layer": "D-Economy",
            "bos_uri": "bos://D-Economy/governor",
            "capabilities": [
                "economy.conservation.check",
                "economy.balance.get",
                "economy.health_check",
            ],
            "constraint": "M0_CONSERVATION_AXIOM",
            "conservation_ratio_max": CONSERVATION_RATIO_MAX,
        }

    def heartbeat(self) -> dict:
        """Lightweight liveness probe for the governor.

        Returns:
            dict with ``alive``, ``warnings_issued``, and ``metrics``.
        """
        with self._lock:
            warnings = self._warnings_issued
            metrics_snapshot = dict(self._metrics)

        return {
            "alive": True,
            "domain": "D-Economy",
            "warnings_issued": warnings,
            "metrics": metrics_snapshot,
            "bos_uri": "bos://D-Economy/governor",
        }

    def accept(self, particle: dict) -> dict:
        """Accept and route a particle (command) to the appropriate handler.

        Supported actions (``particle["action"]``):
            - ``"economy.conservation.check"`` — calls :meth:`check_conservation`
            - ``"economy.balance.get"``        — calls :meth:`get_system_balance`
            - ``"economy.health_check"``       — calls :meth:`health_check`

        Args:
            particle: dict with at minimum ``{"action": "<action_str>"}``

        Returns:
            dict result with ``status`` and action-specific fields.

        Raises:
            ValueError: if ``particle["action"]`` is unsupported or particle
                is not a dict.
        """
        if not isinstance(particle, dict):
            raise ValueError(
                f"EconomicGovernor.accept: particle must be a dict, got {type(particle)}"
            )

        action = particle.get("action", "")
        with self._lock:
            self._metrics["operations"] += 1
            self._metrics["last_ts"] = time.time()

        try:
            if action == "economy.conservation.check":
                nectar = float(particle.get("session_nectar", 0.0))
                eu = float(particle.get("session_eu", 0.0))
                ok = self.check_conservation(nectar, eu)
                return {"status": "ok", "conserved": ok, "action": action}

            elif action == "economy.balance.get":
                balance = self.get_system_balance()
                return {"status": "ok", "action": action, **balance}

            elif action == "economy.health_check":
                result = self.health_check()
                return {"status": "ok", "action": action, "health": result}

            else:
                raise ValueError(
                    f"EconomicGovernor: unknown action '{action}'. "
                    f"Supported: economy.conservation.check, economy.balance.get, economy.health_check"
                )
        except ValueError:
            with self._lock:
                self._metrics["errors"] += 1
            raise
        except (sqlite3.Error, OSError, AttributeError) as exc:
            with self._lock:
                self._metrics["errors"] += 1
            _log.error("[EconomicGovernor.accept] %s failed: %s", action, exc, exc_info=True)
            return {"status": "error", "message": str(exc), "action": action}


# Global singleton
Governor = EconomicGovernor()
