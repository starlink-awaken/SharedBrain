from __future__ import annotations

"""
---
Type: Organ
Status: Stable
Layer: L5-Economy
Summary: Real-time EU balance monitoring with configurable alert thresholds.
Authority: organs/D-Economy/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Balance_Monitor
# 内涵 ≝ {ThresholdCheck, AlertDispatch, BackgroundPolling}
# 外延 ≝ {m | m ∈ D-Economy ∧ monitors(m, EU_Balances)}
# 功能 ⊢ {StartMonitor, CheckBalances, FireAlerts, GetRecentAlerts}
# =============================================================================
import logging
import os
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "EUMonitor requires BaseMembrane for EU accounting; refusing to "
        "degrade silently to a plain object."
    ) from exc

_log = logging.getLogger(__name__)


@dataclass
class EUAlert:
    """Represents a fired EU balance alert."""

    agent_id: str
    current_balance: float
    threshold: float
    alert_type: str  # "low_balance" | "budget_exceeded" | "metabolic_degradation"
    timestamp: float = field(default_factory=time.time)


class EUMonitor(BaseMembrane):
    """Monitors EU balances and fires alerts when thresholds are crossed.

    Usage::

        monitor = EUMonitor(ledger)
        monitor.register_alert_callback(lambda alert: print(alert))
        monitor.start()
        # … later …
        monitor.stop()
    """

    LOW_BALANCE_THRESHOLD: float = float(os.environ.get("BOS_EU_LOW_THRESHOLD", "100"))
    CHECK_INTERVAL: float = float(os.environ.get("BOS_EU_CHECK_INTERVAL", "30"))

    def __init__(self, ledger: object) -> None:
        """Initialise the monitor.

        Args:
            ledger: An EnergyLedger (or compatible) instance.  Must expose a
                    ``get_all_balances() -> dict[str, float]`` method for
                    per-agent monitoring.  Falls back to ``get_balance()`` for
                    a single system-wide check when that method is absent.
        """
        super().__init__(metadata_path="D-Economy/organs/eu_monitor.py")
        self._ledger = ledger
        self._alerts: list[EUAlert] = []
        self._alert_callbacks: list[Callable[[EUAlert], None]] = []
        self._running = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

    # ── Public API ────────────────────────────────────────────────────────────

    def register_alert_callback(self, callback: Callable[[EUAlert], None]) -> None:
        """Register a callable invoked whenever an alert fires.

        Args:
            callback: ``callable(EUAlert) -> None``.  Exceptions inside the
                      callback are caught and logged so other callbacks still
                      run.
        """
        self._alert_callbacks.append(callback)

    def start(self) -> None:
        """Start the background monitoring thread (daemon, safe to leak)."""
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True, name="EUMonitor")
        self._thread.start()
        _log.info(
            "EU monitor started (interval=%.0fs, threshold=%.1f EU)",
            self.CHECK_INTERVAL,
            self.LOW_BALANCE_THRESHOLD,
        )

    def stop(self) -> None:
        """Signal the monitor loop to stop after the next sleep cycle."""
        self._running = False

    def check_now(self) -> list[EUAlert]:
        """Perform an immediate balance check and return newly fired alerts.

        Useful for testing and on-demand health probes.

        Returns:
            List of :class:`EUAlert` instances fired during this check.
        """
        before = len(self._alerts)
        self._check_balances()
        with self._lock:
            return list(self._alerts[before:])

    def get_recent_alerts(self, limit: int = 50) -> list[EUAlert]:
        """Return the most recent alerts (up to *limit*)."""
        with self._lock:
            return list(self._alerts[-limit:])

    # ── Background loop ───────────────────────────────────────────────────────

    def _monitor_loop(self) -> None:
        while self._running:
            self._check_balances()
            time.sleep(self.CHECK_INTERVAL)

    # ── Balance check ─────────────────────────────────────────────────────────

    def _check_balances(self) -> None:
        """Check all agent balances and fire alerts when thresholds are crossed."""
        try:
            if hasattr(self._ledger, "get_all_balances"):
                balances: dict[str, float] = self._ledger.get_all_balances()
            else:
                # Fallback: treat the global balance as a single "@System" entry
                balances = {"@System": self._ledger.get_balance()}

            for agent_id, balance in balances.items():
                if balance < self.LOW_BALANCE_THRESHOLD:
                    alert = EUAlert(
                        agent_id=agent_id,
                        current_balance=balance,
                        threshold=self.LOW_BALANCE_THRESHOLD,
                        alert_type="low_balance",
                        timestamp=time.time(),
                    )
                    self._fire_alert(alert)
        except (sqlite3.Error, OSError, ValueError) as exc:
            _log.warning("EU monitor check failed: %s", exc)

    def _fire_alert(self, alert: EUAlert) -> None:
        _log.warning(
            "EU ALERT [%s]: agent=%s balance=%.1f threshold=%.1f",
            alert.alert_type,
            alert.agent_id,
            alert.current_balance,
            alert.threshold,
        )
        with self._lock:
            self._alerts.append(alert)

        for cb in self._alert_callbacks:
            try:
                cb(alert)
            except Exception as exc:  # noqa: BLE001
                _log.error("Alert callback failed: %s", exc)
