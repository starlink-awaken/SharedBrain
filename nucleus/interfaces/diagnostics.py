# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from pathlib import Path

from nucleus.Z_Spore.interfaces.diagnostics import (  # noqa: F401
    CheckStatus,
    CheckResult,
    DiagnosticsReport,
    CheckFn,
    SystemDoctor,
    get_system_doctor,
)

