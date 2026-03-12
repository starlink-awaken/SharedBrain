"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
import logging

"""
配置驱动原型库架构 v1.0.0

提供配置热加载、Schema 验证、事件总线功能模块
"""

from .config_bus import ConfigBus, Event, Subscription
from .config_loader import (
    BOS_CONFIG_SCHEMA,
    Config,
    ConfigLoader,
    ConfigSchema,
    ConfigValidationError,
    FileConfigLoader,
)
from .config_watcher import ChangeType, ConfigChangedEvent, ConfigWatcher
from .hot_reload_manager import HotReloadManager, ReloadResult, ReloadStatus
from .schema_validator import SchemaValidator, ValidationError, ValidationResult, ValidationSeverity

_log = logging.getLogger(__name__)
    # Schema 验证器

__all__ = [
    # Schema 验证器
    "SchemaValidator",
    "ValidationResult",
    "ValidationError",
    "ValidationSeverity",
    # Env-var config loader (new singleton)
    "ConfigLoader",
    "ConfigSchema",
    "ConfigValidationError",
    "BOS_CONFIG_SCHEMA",
    # File-based config loader (backward compat)
    "FileConfigLoader",
    "Config",
    # 配置监听器
    "ConfigWatcher",
    "ConfigChangedEvent",
    "ChangeType",
    # 配置总线
    "ConfigBus",
    "Event",
    "Subscription",
    # 热重载管理器
    "HotReloadManager",
    "ReloadResult",
    "ReloadStatus",
]

__version__ = "1.0.0"
