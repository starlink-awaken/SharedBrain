# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.trace_context import (  # noqa: F401
    TraceSpan,
    TraceContext,
    get_current_trace,
    start_trace,
    clear_trace,
)
