"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Lifecycle Management - 生命周期管理"
---

Lifecycle Management Module

提供系统启动、健康监控和代谢监控。
"""

# Bootloader is a symlink that may be broken
try:
    from nucleus.Z_Microkernel.orchestrator.lifecycle.bootloader import Bootloader
except ImportError:
    Bootloader = None  # type: ignore

from nucleus.Z_Microkernel.orchestrator.lifecycle.health_monitor import HealthMonitor
from nucleus.Z_Microkernel.orchestrator.lifecycle.metabolic_watchdog import MetabolicWatchdog

__all__ = [
    "Bootloader",
    "HealthMonitor",
    "MetabolicWatchdog",
]
