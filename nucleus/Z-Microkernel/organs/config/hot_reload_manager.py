"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for hot_reload_manager.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Hot Reload Manager ≡ Manager
# 内涵 ≝ {Hot, Reload, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HotReloadManager)}
# 功能 ⊢ {Hot_Reload, Reload_Manager, Manager_Init}
# =============================================================================


"""
热重载管理器 v1.0.0
负责配置变更后的组件重载
"""

import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path

from .config_bus import ConfigBus, Event
from .config_loader import Config, FileConfigLoader, ValidationError
from .config_watcher import ChangeType, ConfigChangedEvent

_log = logging.getLogger(__name__)

class ReloadStatus(Enum):
    """重载状态"""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class ReloadResult:
    """重载结果"""

    component_type: str
    component_id: str
    status: ReloadStatus
    timestamp: datetime = field(default_factory=datetime.now)
    error: str | None = None
    metadata: dict = field(default_factory=dict)


class HotReloadManager:
    """
    热重载管理器

    功能:
    - 重载 Worker 配置
    - 重载 Tool 配置
    - 广播变更事件
    - 回滚失败的重载
    """

    def __init__(
        self,
        config_loader: FileConfigLoader,
        config_bus: ConfigBus,
    ):
        """
        初始化热重载管理器

        Args:
            config_loader: 配置加载器
            config_bus: 配置总线
        """
        self.config_loader = config_loader
        self.config_bus = config_bus

        # 已注册的 Worker/Tool 处理器
        self._worker_handlers: dict[str, Callable] = {}
        self._tool_handlers: dict[str, Callable] = {}

        # 重载历史
        self._reload_history: list[ReloadResult] = []

        # 线程池
        self._executor = ThreadPoolExecutor(max_workers=4)

    def register_worker_handler(self, worker_id: str, handler: Callable[[Config], None]):
        """
        注册 Worker 处理器

        Args:
            worker_id: Worker ID
            handler: 处理函数，接收 Config 参数
        """
        self._worker_handlers[worker_id] = handler
        _log.info("[HotReloadManager] 注册 Worker 处理器：{worker_id}")

    def register_tool_handler(self, tool_id: str, handler: Callable[[Config], None]):
        """
        注册 Tool 处理器

        Args:
            tool_id: Tool ID
            handler: 处理函数，接收 Config 参数
        """
        self._tool_handlers[tool_id] = handler
        _log.info("[HotReloadManager] 注册 Tool 处理器：{tool_id}")

    def reload_worker(self, worker_id: str) -> ReloadResult:
        """
        重载 Worker

        Args:
            worker_id: Worker ID 或配置文件路径

        Returns:
            ReloadResult: 重载结果
        """
        return self._reload_component("worker", worker_id)

    def reload_tool(self, tool_id: str) -> ReloadResult:
        """
        重载 Tool

        Args:
            tool_id: Tool ID 或配置文件路径

        Returns:
            ReloadResult: 重载结果
        """
        return self._reload_component("tool", tool_id)

    def _reload_component(self, component_type: str, component_id: str) -> ReloadResult:
        """重载组件的通用实现"""
        result = ReloadResult(
            component_type=component_type,
            component_id=component_id,
            status=ReloadStatus.IN_PROGRESS,
        )

        try:
            # 确定配置路径
            if component_id.endswith(".yaml") or component_id.endswith(".yml"):
                config_path = Path(component_id)
            else:
                config_path = self.config_loader.root_dir / component_type / f"{component_id}.yaml"

            # 加载配置
            config = self.config_loader.load_config(
                str(config_path), component_type, force_reload=True
            )

            # 调用处理器
            handlers = self._worker_handlers if component_type == "worker" else self._tool_handlers

            handler = handlers.get(component_id) or handlers.get(str(config_path))
            if handler:
                handler(config)
                result.status = ReloadStatus.SUCCESS
                result.metadata["config_checksum"] = config.checksum
                _log.info("[HotReloadManager] {component_type} 重载成功：{component_id}")
            else:
                result.status = ReloadStatus.FAILED
                result.error = f"No handler registered for {component_id}"
                _log.info("[HotReloadManager] 未找到处理器：{component_id}")

        except ValidationError as e:
            result.status = ReloadStatus.FAILED
            result.error = str(e)
            _log.info("[HotReloadManager] 配置验证失败：{e}")

        except FileNotFoundError as e:
            result.status = ReloadStatus.FAILED
            result.error = str(e)
            _log.info("[HotReloadManager] 配置文件未找到：{e}")

        except Exception as e:  # noqa: BLE001
            result.status = ReloadStatus.FAILED
            result.error = f"Unexpected error: {e}"
            _log.info("[HotReloadManager] 重载失败：{e}")

        # 记录历史
        self._reload_history.append(result)

        # 广播事件
        self.broadcast_change(
            ConfigChangedEvent(
                path=Path(component_id),
                change_type=ChangeType.MODIFIED,
                data={"reload_result": result.status.value},
            )
        )

        return result

    def broadcast_change(self, event: ConfigChangedEvent):
        """
        广播配置变更事件

        Args:
            event: 配置变更事件
        """
        self.config_bus.publish(Event(topic="config.changed", data=event.to_dict()))
        _log.info("[HotReloadManager] 广播配置变更：{event.path}")

    def get_reload_history(self, limit: int = 10) -> list[ReloadResult]:
        """获取重载历史"""
        return self._reload_history[-limit:]

    def get_reload_statistics(self) -> dict:
        """获取重载统计"""
        total = len(self._reload_history)
        success = sum(1 for r in self._reload_history if r.status == ReloadStatus.SUCCESS)
        failed = sum(1 for r in self._reload_history if r.status == ReloadStatus.FAILED)

        return {
            "total": total,
            "success": success,
            "failed": failed,
            "success_rate": success / total if total > 0 else 0,
        }
