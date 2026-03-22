# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
"""EventEmitter Protocol — clean interface for Z-Microkernel ↔ D-Execution event boundary.

Decouples Z-Microkernel from the concrete ``organs.D_Execution.organs.engine.event_bus``
implementation.  Any object satisfying this Protocol can be injected without
importing from the D-Execution layer at module load time.

ARCH-01: Provides the abstraction layer that keeps Z-Microkernel self-contained.
"""

from __future__ import annotations

import importlib
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class EventEmitter(Protocol):
    """Protocol for event emission — decouples Z-Microkernel from organs.D_Execution EventBus.

    Concrete implementations live in D-Execution; this interface lives in Z-Microkernel
    so that api.py and other kernel code can type-hint against the protocol without
    creating a hard upward dependency.
    """

    def get_instance(self) -> EventEmitter: ...

    def add_listener(self) -> str: ...

    def remove_listener(self, listener_id: str) -> None: ...

    def get_events(self, listener_id: str) -> list[Any]: ...

    def listener_count(self) -> int: ...


def _load_event_bus_class() -> type | None:  # noqa: PLC0415
    """Lazy-load the concrete EventBus class from D-Execution (single crossing point).

    Keeps the Z-Microkernel ↔ D-Execution boundary explicit: only this function
    contains the upward import; all call-sites use this helper instead of
    inlining the import.

    Returns ``None`` when the D-Execution organ is not installed/importable.
    """
    try:
        module = importlib.import_module("organs.D_Execution.organs.engine.event_bus")
        return module.EventBus
    except ImportError:
        return None
