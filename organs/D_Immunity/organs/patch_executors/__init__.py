"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Patch executors for FederationHealer - actually execute healing patches
---

Patch Executors - 补丁执行器

将 FederationHealer 生成的补丁实际执行到系统中。
支持配置更新、进程重启、组件隔离等操作。
"""

from __future__ import annotations

from .base import PatchExecutor, BackupResult, ExecuteResult, RollbackResult
from .config_executor import ConfigExecutor
from .process_executor import ProcessExecutor
from .quarantine_executor import QuarantineExecutor

__all__ = [
    "PatchExecutor",
    "BackupResult",
    "ExecuteResult",
    "RollbackResult",
    "ConfigExecutor",
    "ProcessExecutor",
    "QuarantineExecutor",
]
