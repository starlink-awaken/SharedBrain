# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations


class HatchTimeoutError(TimeoutError):
    """Raised when a worker process does not start within the hatch timeout."""


class HatchError(RuntimeError):
    """Raised when a worker process exits immediately (hatch failure)."""
