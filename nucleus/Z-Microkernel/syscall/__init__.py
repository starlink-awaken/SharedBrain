"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Syscall Gateway - 系统调用权限门防"
---

Syscall Gateway Module

提供统一的系统调用入口和权限控制。
"""

from nucleus.Z_Microkernel.syscall.security_manager import SecurityManager
from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield

__all__ = [
    "SecurityManager",
    "SovereignShield",
]
