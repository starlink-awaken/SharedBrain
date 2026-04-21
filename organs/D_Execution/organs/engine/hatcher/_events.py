# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_DEFAULT_HATCH_TIMEOUT_S: float = 30.0
_PROCESS_POLL_INTERVAL_S: float = 0.25


def _emit_hatcher_event(event_type: str, payload: dict) -> None:
    """Emit a best-effort EventBus event from Hatcher — never raises."""
    try:
        import importlib as _il  # noqa: PLC0415

        _eb = _il.import_module("organs.D_Execution.organs.engine.event_bus")
        _eb.EventBus.get_instance().publish(_eb.make_event(event_type, "hatcher", payload))
    except (ImportError, ModuleNotFoundError, RuntimeError):  # noqa: BLE001
        pass
