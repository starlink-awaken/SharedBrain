"""
配置驱动原型库架构 v1.0.0

提供配置热加载、Schema 验证、事件总线功能模块
"""

from .config_bus import ConfigBus, Event, Subscription
from .config_loader import Config, ConfigLoader
from .config_watcher import ChangeType, ConfigChangedEvent, ConfigWatcher
from .hot_reload_manager import HotReloadManager, ReloadResult, ReloadStatus
from .schema_validator import SchemaValidator, ValidationError, ValidationResult, ValidationSeverity

__all__ = [
    # Schema 验证器
    "SchemaValidator",
    "ValidationResult",
    "ValidationError",
    "ValidationSeverity",
    # 配置加载器
    "ConfigLoader",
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
