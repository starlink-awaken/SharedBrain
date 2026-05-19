from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for config_watcher.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Watcher ≡ Module
# 内涵 ≝ {Config, Watcher}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConfigWatcher)}
# 功能 ⊢ {Config_Watcher, Init_Config, Validate_Watcher}
# =============================================================================


"""
配置监听器 v1.0.0
负责监听配置文件变更
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from threading import Event, Thread

from watchdog.events import (
    FileSystemEvent,
    FileSystemEventHandler,
)
from watchdog.observers import Observer

_log = logging.getLogger(__name__)


class ChangeType(Enum):
    """变更类型"""

    CREATED = "created"
    MODIFIED = "modified"
    DELETED = "deleted"


@dataclass
class ConfigChangedEvent:
    """配置变更事件"""

    path: Path
    change_type: ChangeType
    timestamp: datetime = field(default_factory=datetime.now)
    data: dict | None = None

    def to_dict(self) -> dict:
        return {
            "path": str(self.path),
            "change_type": self.change_type.value,
            "timestamp": self.timestamp.isoformat(),
            "data": self.data,
        }


class ConfigChangeHandler(FileSystemEventHandler):
    """文件系统变更处理器"""

    def __init__(self, callback: Callable[[ConfigChangedEvent], None]):
        super().__init__()
        self.callback = callback
        self._debounce_timers: dict[Path, Thread] = {}
        self._debounce_seconds = 0.5
        self._stop_events: dict[Path, Event] = {}

    def _debounce(self, path: Path, change_type: ChangeType):
        """防抖处理"""
        # 取消之前的定时器
        if path in self._stop_events:
            self._stop_events[path].set()
            if path in self._debounce_timers:
                self._debounce_timers[path].join(timeout=1)

        # 创建新的停止事件
        stop_event = Event()
        self._stop_events[path] = stop_event

        def trigger():
            if not stop_event.wait(self._debounce_seconds):
                event = ConfigChangedEvent(path=path, change_type=change_type)
                self.callback(event)

        timer = Thread(target=trigger, daemon=True)
        self._debounce_timers[path] = timer
        timer.start()

    def on_modified(self, event: FileSystemEvent):
        if not event.is_directory and event.src_path.endswith((".yaml", ".yml")):
            self._debounce(Path(event.src_path), ChangeType.MODIFIED)

    def on_created(self, event: FileSystemEvent):
        if not event.is_directory and event.src_path.endswith((".yaml", ".yml")):
            self._debounce(Path(event.src_path), ChangeType.CREATED)

    def on_deleted(self, event: FileSystemEvent):
        if not event.is_directory and event.src_path.endswith((".yaml", ".yml")):
            self._debounce(Path(event.src_path), ChangeType.DELETED)


class ConfigWatcher:
    """
    配置监听器

    功能:
    - 监听目录下的配置文件变更
    - 防抖处理避免频繁触发
    - 支持多个监听目录
    - 提供变更回调
    """

    def __init__(self, debounce_seconds: float = 0.5):
        """
        初始化配置监听器

        Args:
            debounce_seconds: 防抖时间（秒）
        """
        self.debounce_seconds = debounce_seconds

        # Observer 实例
        self._observer: Observer | None = None

        # 监听的目录
        self._watched_dirs: set[Path] = set()

        # 回调函数列表
        self._callbacks: list[Callable[[ConfigChangedEvent], None]] = []

        # 运行状态
        self._running = False
        self._handler: ConfigChangeHandler | None = None

    def watch(self, directory: str):
        """
        监听目录

        Args:
            directory: 目录路径
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        if not dir_path.is_dir():
            raise NotADirectoryError(f"Not a directory: {directory}")

        self._watched_dirs.add(dir_path)
        _log.info("[ConfigWatcher] 添加监听目录：{directory}")

        # 如果已在运行，重新创建 observer
        if self._running:
            self._restart_observer()

    def on_change(self, callback: Callable[[ConfigChangedEvent], None]):
        """
        注册变更回调

        Args:
            callback: 回调函数，接收 ConfigChangedEvent 参数
        """
        self._callbacks.append(callback)
        _log.info("[ConfigWatcher] 注册回调：{callback.__name__}")

    def debounce(self, seconds: float):
        """
        设置防抖时间

        Args:
            seconds: 防抖时间（秒）
        """
        self.debounce_seconds = seconds
        _log.info("[ConfigWatcher] 设置防抖时间：{seconds}s")

    def start(self):
        """启动监听"""
        if self._running:
            _log.info("[ConfigWatcher] 已在运行中")
            return

        if not self._watched_dirs:
            _log.info("[ConfigWatcher] 没有监听目录，请先调用 watch()")
            return

        # 创建处理器
        def handle_event(event: ConfigChangedEvent):
            for callback in self._callbacks:
                try:
                    callback(event)
                except Exception:  # noqa: BLE001
                    _log.info("[ConfigWatcher] 回调执行失败：{callback.__name__}, 错误：{e}")

        self._handler = ConfigChangeHandler(handle_event)
        self._handler._debounce_seconds = self.debounce_seconds

        # 创建并启动 observer
        self._observer = Observer()
        for dir_path in self._watched_dirs:
            self._observer.schedule(self._handler, str(dir_path), recursive=False)

        self._observer.start()
        self._running = True
        _log.info("[ConfigWatcher] 启动监听，目录：{[str(d) for d in self._watched_dirs]}")

    def stop(self):
        """停止监听"""
        if not self._running:
            return

        if self._observer:
            self._observer.stop()
            self._observer.join(timeout=5)

        self._running = False
        _log.info("[ConfigWatcher] 停止监听")

    def _restart_observer(self):
        """重新启动 observer"""
        self.stop()
        self.start()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
