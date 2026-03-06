"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Backward-compat re-export shim for MetabolicWatchdog'
---
"""

# =============================================================================
# Backward-compat re-export shim
# =============================================================================
# MetabolicWatchdog now lives in nucleus/Z-Microkernel/organs/metabolic_watchdog.py
# This file is kept so that any existing imports of
#   organs.D_Economy.organs.metabolic_watchdog
# continue to work unchanged.
# DO NOT add new logic here — extend nucleus.Z_Microkernel.organs.metabolic_watchdog instead.
# =============================================================================

import logging

from nucleus.Z_Microkernel.organs.metabolic_watchdog import (  # noqa: F401
    EU_STARVATION_THRESHOLD,
    HEARTBEAT_TIMEOUT_S,
    POLL_INTERVAL_S,
    SIGTERM_GRACE_S,
    MetabolicWatchdog,
    _WorkerTrack,
)

_log = logging.getLogger(__name__)

__all__ = [
    "MetabolicWatchdog",
    "_WorkerTrack",
    "EU_STARVATION_THRESHOLD",
    "HEARTBEAT_TIMEOUT_S",
    "POLL_INTERVAL_S",
    "SIGTERM_GRACE_S",
]
