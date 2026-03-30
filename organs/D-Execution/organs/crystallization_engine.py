# ---
# Type: Module
# Status: ACTIVE
# Layer: L3
# Domain: D-Execution
# ---
"""Facade: Lazy re-export from D-Harness crystallization_engine seam."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Harness.organs.validation.crystallization_engine import (
        CrystallizationEngine,
    )


def __getattr__(name: str) -> Any:
    if name != "CrystallizationEngine":
        raise AttributeError(name)

    from organs.D_Harness.organs.validation.crystallization_engine import (
        CrystallizationEngine,
    )

    return CrystallizationEngine

__all__ = ["CrystallizationEngine"]
