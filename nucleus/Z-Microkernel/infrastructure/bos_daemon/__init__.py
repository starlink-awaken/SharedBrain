"""
---
Type: Package
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: B-OS Daemon package — health server + FastAPI RPC application.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
from __future__ import annotations

__all__ = ["BosDaemon", "metrics"]


def __getattr__(name: str):
    """Lazy export to avoid pre-importing ``bos_daemon.main`` during ``-m`` runs."""
    if name in {"BosDaemon", "metrics"}:
        from bos_daemon.main import BosDaemon, metrics

        exports = {"BosDaemon": BosDaemon, "metrics": metrics}
        return exports[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
