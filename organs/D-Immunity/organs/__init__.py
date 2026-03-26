"""D-Immunity organs package."""

from __future__ import annotations

from collections.abc import Callable
from importlib import import_module

from organs.D_Immunity.organs.llm_retry import ExponentialBackoff  # noqa: F401


def __getattr__(name: str) -> Callable[[], object]:
    """Expose stable D-Immunity shared factories lazily."""
    if name != "get_extension_security_validator":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = import_module(
        "organs.D_Immunity.organs.extension_security_validator"
    )
    factory = value.get_extension_security_validator
    globals()[name] = factory
    return factory

__all__ = [
    "ExponentialBackoff",
    "get_extension_security_validator",
]
