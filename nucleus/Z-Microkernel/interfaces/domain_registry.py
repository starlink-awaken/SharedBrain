# ---
# domain: D-Microkernel
# layer: utility
# status: active
# ---
from __future__ import annotations

from threading import RLock
from typing import Any, ClassVar


class DomainRegistry:
    """Compatibility registry for optional cross-domain lookups."""

    _lock: ClassVar[RLock] = RLock()
    _symbols: ClassVar[dict[str, Any]] = {}
    _execution_handlers: ClassVar[dict[str, Any]] = {}
    _route_registrars: ClassVar[dict[str, Any]] = {}
    _slo_recorder: ClassVar[Any | None] = None
    _trace_integrator: ClassVar[Any | None] = None

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._symbols = {}
            cls._execution_handlers = {}
            cls._route_registrars = {}
            cls._slo_recorder = None
            cls._trace_integrator = None

    @classmethod
    def register_symbol(cls, name: str, value: Any) -> None:
        with cls._lock:
            cls._symbols[name] = value

    @classmethod
    def get_symbol(cls, name: str) -> Any | None:
        return cls._symbols.get(name)

    @classmethod
    def register_execution_handler(cls, name: str, handler: Any) -> None:
        with cls._lock:
            cls._execution_handlers[name] = handler

    @classmethod
    def get_execution_handler(cls, name: str) -> Any | None:
        return cls._execution_handlers.get(name)

    @classmethod
    def register_route_registrar(cls, name: str, registrar: Any) -> None:
        with cls._lock:
            cls._route_registrars[name] = registrar

    @classmethod
    def get_route_registrar(cls, name: str) -> Any | None:
        return cls._route_registrars.get(name)

    @classmethod
    def set_slo_recorder(cls, recorder: Any) -> None:
        with cls._lock:
            cls._slo_recorder = recorder

    @classmethod
    def get_slo_recorder(cls) -> Any | None:
        return cls._slo_recorder

    @classmethod
    def set_trace_integrator(cls, integrator: Any) -> None:
        with cls._lock:
            cls._trace_integrator = integrator

    @classmethod
    def get_trace_integrator(cls) -> Any | None:
        return cls._trace_integrator
