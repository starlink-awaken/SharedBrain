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
# Event Interface ≡ Module
# 内涵 ≝ {Event, Interface}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EventInterface)}
# 功能 ⊢ {Event_Interface, Init_Event, Validate_Interface}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: infrastructure
# status: active
# ---
"""EventEmitter Protocol — clean interface for Z-Microkernel ↔ D-Execution event boundary.

Resolves the EventBus implementation via DomainRegistry.
D-Execution organ must register at startup:
  DomainRegistry.register_symbol("EventBus", EventBus)

ARCH-01: Provides the abstraction layer that keeps Z-Microkernel self-contained.
"""


from typing import Any, Protocol, runtime_checkable

from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry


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
    """Lazy-load the concrete EventBus class via DomainRegistry (single crossing point).

    Keeps the Z-Microkernel ↔ D-Execution boundary explicit: only this function
    contains the upward lookup; all call-sites use this helper instead of
    inlining the import.

    Returns ``None`` when the D-Execution organ has not registered.
    """
    return DomainRegistry.get_symbol("EventBus")
