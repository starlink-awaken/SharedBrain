"""
---
Type: Module (shim)
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# health_controller.py — backward-compatibility shim
# =============================================================================
# This file exists so that ``from .health_controller import ...`` still works.
# The actual implementation has been moved to ``health/`` sub-package.
# =============================================================================

from .health import *  # noqa: F403

# Re-export symbols that api.py explicitly imports
from .health import (  # noqa: F401, E402
    _check_daemon_runtime,
    _check_database,
    _check_mcp_server,
    _check_workers,
    _overall_status,
    heartbeat_loop,
    router,
    sse_events_stream_endpoint,
)
