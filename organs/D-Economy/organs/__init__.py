"""D-Economy organs package."""

from __future__ import annotations

from importlib import import_module


def __getattr__(name: str):
    """Expose stable D-Economy shared factories lazily."""
    if name != "get_ledger":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = import_module(
        "organs.D_Economy.organs.energy_ledger"
    )
    factory = value.get_ledger
    globals()[name] = factory
    return factory


__all__ = ["get_ledger"]
