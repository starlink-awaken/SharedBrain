# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.trace_context import (  # noqa: F401
    TraceContext,
    TraceSpan,
    clear_trace,
    get_current_trace,
    start_trace,
)
