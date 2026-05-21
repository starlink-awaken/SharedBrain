"""
---
Type: Module
Status: ACTIVE (legacy wrapper)
Layer: L4
Summary: Legacy compatibility wrapper — redirects to D-Monitoring TelemetryCollector.
Authority: nuclei/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

from importlib import import_module

_TARGET_MODULE = "organs.D_Monitoring.organs.telemetry"
__all__ = ["ResourceTelemetry"]  # noqa: F822


def __getattr__(name: str) -> object:
    if name == "ResourceTelemetry":
        module = import_module(_TARGET_MODULE)
        return module.TelemetryCollector
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
