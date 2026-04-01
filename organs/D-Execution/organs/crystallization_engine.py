# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    CrystallizationEngine: Any


def __getattr__(name: str) -> Any:
    if name != "CrystallizationEngine":
        raise AttributeError(name)

    try:
        module = import_module("organs.D_Harness.organs.validation.crystallization_engine")
        value = getattr(module, name)
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise AttributeError(name) from exc

    return value

__all__ = ["CrystallizationEngine"]
