# =============================================================================
# Backward-compat re-export shim
# =============================================================================
# MetabolicWatchdog now lives in nucleus/Z-Microkernel/organs/metabolic_watchdog.py
# This file is kept so that any existing imports of
#   organs.D_Economy.organs.metabolic_watchdog
# continue to work unchanged.
# DO NOT add new logic here — extend nucleus.Z_Microkernel.organs.metabolic_watchdog instead.
# =============================================================================

from nucleus.Z_Microkernel.organs.metabolic_watchdog import (  # noqa: F401
    EU_STARVATION_THRESHOLD,
    HEARTBEAT_TIMEOUT_S,
    MetabolicWatchdog,
    POLL_INTERVAL_S,
    SIGTERM_GRACE_S,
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
