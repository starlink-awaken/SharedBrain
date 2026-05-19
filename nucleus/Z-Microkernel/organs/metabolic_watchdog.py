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
# Metabolic Watchdog ≡ Module
# 内涵 ≝ {Metabolic, Watchdog}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MetabolicWatchdog)}
# 功能 ⊢ {Metabolic_Watchdog, Init_Metabolic, Validate_Watchdog}
# =============================================================================

"""
---
Type: Monitor
Status: Active
Layer: L2
Summary: Metabolic watchdog monitoring agent health and freezing misbehaving agents
Owner: bos-core
Version: 1.0.0
---
Stub MetabolicWatchdog — minimal implementation for tests."""
import json
import logging
import sqlite3
import time
import uuid

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)


class MetabolicWatchdog:
    """Monitors agent metabolic health and freezes misbehaving agents."""

    def __init__(self, synapse_registry=None, postmortem_db: str | None = None):
        self._synapse_registry = synapse_registry
        self._postmortem_db = postmortem_db

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        _log.debug("[MetabolicWatchdog] start")

    def stop(self) -> None:
        _log.debug("[MetabolicWatchdog] stop")

    # ------------------------------------------------------------------
    # Internal helpers (tested directly)
    # ------------------------------------------------------------------

    def _write_postmortem(
        self,
        agent_id: str,
        reason: str,
        details: dict | None = None,
    ) -> None:
        """Write a postmortem record to the SQLite database."""
        if not self._postmortem_db:
            _log.debug("[MetabolicWatchdog] no postmortem_db configured, skipping")
            return

        record_id = str(uuid.uuid4())
        timestamp = time.time()
        details_json = json.dumps(details or {})

        with managed_connection(sqlite3.connect(self._postmortem_db)) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS postmortem_log (
                    id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    details TEXT,
                    timestamp REAL NOT NULL
                )"""
            )
            conn.execute(
                "INSERT INTO postmortem_log (id, agent_id, reason, details, timestamp) "
                "VALUES (?, ?, ?, ?, ?)",
                (record_id, agent_id, reason, details_json, timestamp),
            )
        _log.debug(
            "[MetabolicWatchdog] postmortem written for agent %s reason=%s", agent_id, reason
        )

    def _freeze_agent(self, agent_id: str) -> None:
        """Quarantine an agent via the synapse registry."""
        if self._synapse_registry is not None:
            try:
                self._synapse_registry.quarantine(agent_id)
                _log.info("[MetabolicWatchdog] agent %s quarantined", agent_id)
            except (OSError, ValueError, RuntimeError) as exc:
                _log.warning("[MetabolicWatchdog] quarantine failed for %s: %s", agent_id, exc)
        else:
            _log.warning("[MetabolicWatchdog] no registry — cannot freeze agent %s", agent_id)
