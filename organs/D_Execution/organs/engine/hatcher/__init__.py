# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""hatcher sub-package: subprocess/thread spawning for Swarm workers."""
from __future__ import annotations

from ._events import _emit_hatcher_event
from .core import Hatcher
from .exceptions import HatchError, HatchTimeoutError
from .thread_worker import (
    _INTERNAL_THREAD_EXECUTORS,
    _thread_worker,
    register_internal_executor,
)

__all__ = [
    "Hatcher",
    "HatchError",
    "HatchTimeoutError",
    "register_internal_executor",
    "_INTERNAL_THREAD_EXECUTORS",
    "_thread_worker",
    "_emit_hatcher_event",
]
