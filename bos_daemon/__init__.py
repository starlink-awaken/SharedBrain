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

from bos_daemon.main import BosDaemon, metrics

__all__ = ["BosDaemon", "metrics"]
