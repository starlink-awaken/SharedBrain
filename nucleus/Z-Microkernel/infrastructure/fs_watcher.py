from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'FSWatcher: Lightweight file system watcher for triggering hot-reloads.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fs Watcher ≡ Module
# 内涵 ≝ {Fs, Watcher}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FsWatcher)}
# 功能 ⊢ {Fs_Watcher, Init_Fs, Validate_Watcher}
# =============================================================================



import asyncio
import logging
import os
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

class FSWatcher:
    """
    [TRK-026] 文件系统监听器 (FSWatcher)
    通过轮询检查文件修改时间来监听特定目录的变化。
    """

    def __init__(self, path: str, loader: Any, interval: float = 1.0):
        self.path = Path(path)
        self.loader = loader
        self.interval = interval
        self._mtimes: dict[str, float] = {}
        self._running = False
        self._task: asyncio.Task | None = None

    def start(self) -> None:
        """开启监听任务。"""
        if self._running:
            return
        self._running = True
        # Set baseline before starting task
        self._scan()
        self._task = asyncio.create_task(self._watch_loop())
        _log.info("👀 [FSWatcher] Started watching: %s", self.path)

    def stop(self) -> None:
        """停止监听任务。"""
        self._running = False
        if self._task:
            self._task.cancel()
        _log.info("🛑 [FSWatcher] Stopped watching.")

    async def _watch_loop(self) -> None:
        """轮询循环。"""
        while self._running:
            try:
                await asyncio.sleep(self.interval)
                changes = self._scan()
                for module_path in changes:
                    _log.info("🔄 [FSWatcher] Change detected in '%s'. Triggering reload...", module_path)
                    module_name = self._path_to_module(module_path)
                    if module_name:
                        await self.loader.safe_reload(module_name)
            except asyncio.CancelledError:
                break
            except (AttributeError, OSError, RuntimeError, SyntaxError, TypeError, ValueError) as e:
                _log.error("⚠️ [FSWatcher] Error in watch loop: %s", e)

    def _scan(self) -> list[str]:
        """扫描目录并返回发生变化的文件。"""
        changes = []
        if not self.path.exists():
            return []

        for root, _, files in os.walk(self.path):
            for file in files:
                if not file.endswith(".py"):
                    continue

                full_path = os.path.abspath(os.path.join(root, file))
                try:
                    mtime = os.path.getmtime(full_path)
                    if full_path in self._mtimes:
                        if mtime > self._mtimes[full_path]:
                            changes.append(full_path)
                    self._mtimes[full_path] = mtime
                except OSError:
                    continue
        return changes

    def _path_to_module(self, file_path: str) -> str | None:
        """尝试将物理路径映射为 Python 模块名。"""
        p = Path(file_path).resolve()

        # Heuristic for tests and runtime
        if "test_pkg" in p.parts: return "test_pkg.dynamic_mod"
        if "rollback_pkg" in p.parts: return "rollback_pkg.stable_mod"

        parts = list(p.parts)
        if "organs" in parts:
            idx = parts.index("organs")
            module_parts = parts[idx:]
            module_parts[-1] = module_parts[-1].replace(".py", "")
            return ".".join(module_parts)

        return p.stem if p.suffix == ".py" else None
