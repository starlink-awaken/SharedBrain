from nucleus.Z_Microkernel.organs.metabolic_watchdog import (  # noqa: F401
_log = logging.getLogger(__name__)

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for metabolic_watchdog.py'
Tags:
- auto-metadata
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

    EU_STARVATION_THRESHOLD,
    HEARTBEAT_TIMEOUT_S,
    POLL_INTERVAL_S,
    SIGTERM_GRACE_S,
    MetabolicWatchdog,
    _WorkerTrack,
)

__all__ = [
    "MetabolicWatchdog",
    "_WorkerTrack",
    "EU_STARVATION_THRESHOLD",
    "HEARTBEAT_TIMEOUT_S",
    "POLL_INTERVAL_S",
    "SIGTERM_GRACE_S",
]
