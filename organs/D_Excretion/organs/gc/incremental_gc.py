from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: IncrementalGC — concurrent mark-sweep with memory pressure awareness
Tags:
- gc
- incremental
- concurrent
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Incremental GC ≡ Collector
# 内涵 ≝ {Incremental, GC, Collector}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, IncrementalGC)}
# 功能 ⊢ {Incremental_GC, Init_GC, Validate_Collector}
# =============================================================================
import enum
import logging
import os
import sqlite3
import threading
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


_log = logging.getLogger(__name__)


class GCPhase(enum.Enum):
    """垃圾回收的阶段枚举。"""

    IDLE = "idle"
    MARKING = "marking"
    SWEEPING = "sweeping"
    PAUSED = "paused"


@dataclass
class GCStats:
    """垃圾回收统计信息。"""

    phase: GCPhase = GCPhase.IDLE
    marked_count: int = 0
    swept_count: int = 0
    last_cycle_duration: float = 0.0
    total_cycles: int = 0
    memory_recovered_bytes: int = 0
    last_cycle_time: float | None = None
    pause_count: int = 0


@dataclass
class GCConfig:
    """垃圾回收配置。"""

    mark_batch_size: int = 1000
    sweep_batch_size: int = 500
    max_cycle_time: float = 5.0  # seconds
    pressure_threshold: float = 0.8  # memory usage ratio
    concurrent_sweep: bool = True
    auto_trigger: bool = True
    check_interval: float = 60.0  # seconds


class IncrementalGC(BaseMembrane):
    """增量式垃圾回收器 - 支持并发标记-清除和内存压力感知。

    将GC操作分解为小批次执行，避免长时间阻塞，同时根据内存压力
    动态调整回收策略。
    """

    def __init__(self, root: Path | None = None, config: GCConfig | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/incremental_gc.py")
        self.root = Path(root or os.environ.get("BOS_ROOT", "."))
        self.config = config or GCConfig()

        self._stats = GCStats()
        self._phase = GCPhase.IDLE
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._worker_thread: threading.Thread | None = None
        self._mark_queue: deque[str] = deque()
        self._sweep_queue: deque[tuple[str, int]] = deque()

        # 压力监控
        self._memory_baseline: int | None = None
        self._last_pressure_check = time.time()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_memory_usage(self) -> dict[str, int]:
        """获取当前内存使用情况。"""
        import psutil

        process = psutil.Process()
        mem_info = process.memory_info()
        return {
            "rss": mem_info.rss,
            "vms": mem_info.vms,
            "available": psutil.virtual_memory().available,
        }

    def _calculate_pressure(self) -> float:
        """计算内存压力 (0.0 - 1.0)。"""
        try:
            usage = self._get_memory_usage()
            total = usage["rss"] + usage["available"]
            if total == 0:
                return 0.0
            return usage["rss"] / total
        except (RuntimeError, ImportError, AttributeError, KeyError):
            return 0.0

    def _get_db_paths(self) -> list[Path]:
        """获取需要扫描的数据库路径。"""
        paths = []
        for domain in ["D-Memory", "D-Economy", "D-Immunity"]:
            try:
                db_path = self.root / str(
                    ProjectPaths.get_db_path(domain.lower(), f"{domain.lower()}.db")
                )
                if db_path.exists():
                    paths.append(db_path)
            except (KeyError, AttributeError):
                continue
        return paths

    def _mark_phase(self) -> int:
        """执行标记阶段的增量批次。"""
        marked = 0
        batch_size = self.config.mark_batch_size

        # 如果队列为空，扫描数据库填充队列
        if not self._mark_queue:
            for db_path in self._get_db_paths():
                try:
                    conn = sqlite3.connect(str(db_path))
                    conn.row_factory = sqlite3.Row
                    tables = conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                    for tbl in tables:
                        tbl_name = tbl["name"]
                        cols = [
                            c["name"]
                            for c in conn.execute(f"PRAGMA table_info({tbl_name})").fetchall()
                        ]
                        if "created_at" in cols or "timestamp" in cols:
                            time_col = "created_at" if "created_at" in cols else "timestamp"
                            rows = conn.execute(
                                f"SELECT rowid, {time_col} FROM {tbl_name} "
                                f"ORDER BY {time_col} ASC LIMIT ?",
                                (batch_size * 2,),
                            ).fetchall()
                            for r in rows:
                                self._mark_queue.append(f"{db_path}:{tbl_name}:{r[0]}")
                    conn.close()
                except (sqlite3.Error, KeyError, AttributeError, OSError) as e:
                    _log.warning("Mark phase scan error in %s: %s", db_path, e)

        # 处理标记队列
        for _ in range(min(batch_size, len(self._mark_queue))):
            if self._mark_queue:
                item_ref = self._mark_queue.popleft()
                self._sweep_queue.append((item_ref, time.time()))
                marked += 1

        return marked

    def _sweep_phase(self) -> int:
        """执行清除阶段的增量批次。"""
        swept = 0
        batch_size = self.config.sweep_batch_size
        now = time.time()
        recovered = 0

        for _ in range(min(batch_size, len(self._sweep_queue))):
            if not self._sweep_queue:
                break

            item_ref, marked_time = self._sweep_queue[0]
            age = now - marked_time

            # 只清除超过TTL的项目
            if age > 3600:  # 1 hour default TTL
                self._sweep_queue.popleft()
                try:
                    db_path, table, rowid = item_ref.split(":", 2)
                    conn = sqlite3.connect(db_path)
                    cursor = conn.execute(f"DELETE FROM {table} WHERE rowid = ?", (int(rowid),))
                    conn.commit()
                    recovered += cursor.rowcount
                    conn.close()
                    swept += 1
                except (sqlite3.Error, ValueError, TypeError, OSError) as e:
                    _log.debug("Sweep error for %s: %s", item_ref, e)
            else:
                break

        with self._lock:
            self._stats.memory_recovered_bytes += recovered * 1024  # estimate

        return swept

    def _gc_worker(self) -> None:
        """GC工作线程的主循环。"""
        cycle_start = time.time()

        while not self._stop_event.is_set():
            try:
                pressure = self._calculate_pressure()

                # 根据内存压力调整策略
                if pressure > self.config.pressure_threshold:
                    # 高压力：加速GC
                    self.config.mark_batch_size = min(5000, self.config.mark_batch_size * 2)
                    self.config.sweep_batch_size = min(2000, self.config.sweep_batch_size * 2)
                else:
                    # 正常压力：使用标准配置
                    self.config.mark_batch_size = 1000
                    self.config.sweep_batch_size = 500

                # 状态机
                if self._phase == GCPhase.IDLE:
                    if self.config.auto_trigger and pressure > 0.5:
                        self._phase = GCPhase.MARKING
                        self._stats.phase = GCPhase.MARKING
                        cycle_start = time.time()
                        _log.info("Starting GC cycle (pressure=%.2f)", pressure)

                elif self._phase == GCPhase.MARKING:
                    marked = self._mark_phase()
                    with self._lock:
                        self._stats.marked_count += marked

                    if not self._mark_queue:
                        self._phase = GCPhase.SWEEPING
                        self._stats.phase = GCPhase.SWEEPING
                        _log.debug("Mark phase complete, starting sweep")

                elif self._phase == GCPhase.SWEEPING:
                    if self.config.concurrent_sweep:
                        # 并发清除：在后台线程中执行
                        swept = self._sweep_phase()
                    else:
                        swept = self._sweep_phase()

                    with self._lock:
                        self._stats.swept_count += swept

                    if not self._sweep_queue:
                        cycle_duration = time.time() - cycle_start
                        with self._lock:
                            self._stats.last_cycle_duration = cycle_duration
                            self._stats.last_cycle_time = time.time()
                            self._stats.total_cycles += 1
                            self._stats.phase = GCPhase.IDLE
                            self._phase = GCPhase.IDLE
                        _log.info(
                            "GC cycle complete: marked=%d swept=%d duration=%.2fs",
                            self._stats.marked_count,
                            self._stats.swept_count,
                            cycle_duration,
                        )

                # 检查是否超时
                if self._phase != GCPhase.IDLE:
                    elapsed = time.time() - cycle_start
                    if elapsed > self.config.max_cycle_time:
                        _log.warning("GC cycle timeout, pausing")
                        self._phase = GCPhase.PAUSED
                        self._stats.phase = GCPhase.PAUSED
                        with self._lock:
                            self._stats.pause_count += 1

                self._stop_event.wait(timeout=0.1)

            except (RuntimeError, KeyError, AttributeError) as e:
                _log.error("GC worker error: %s", e)
                self._phase = GCPhase.IDLE
                self._stats.phase = GCPhase.IDLE

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        """启动增量GC工作线程。"""
        if self._worker_thread and self._worker_thread.is_alive():
            _log.warning("GC worker already running")
            return

        self._stop_event.clear()
        self._worker_thread = threading.Thread(
            target=self._gc_worker, daemon=True, name="IncrementalGC-worker"
        )
        self._worker_thread.start()
        self.status = "active"
        _log.info("Incremental GC started")

    def stop(self) -> None:
        """停止增量GC工作线程。"""
        if self._worker_thread and self._worker_thread.is_alive():
            self._stop_event.set()
            self._worker_thread.join(timeout=5)
        self.status = "inactive"
        _log.info("Incremental GC stopped")

    def request_cycle(self) -> None:
        """请求立即开始一个新的GC周期。"""
        with self._lock:
            if self._phase == GCPhase.IDLE:
                self._phase = GCPhase.MARKING
                self._stats.phase = GCPhase.MARKING
                _log.info("Manual GC cycle requested")

    def get_stats(self) -> GCStats:
        """获取当前GC统计信息。"""
        with self._lock:
            return GCStats(
                phase=self._stats.phase,
                marked_count=self._stats.marked_count,
                swept_count=self._stats.swept_count,
                last_cycle_duration=self._stats.last_cycle_duration,
                total_cycles=self._stats.total_cycles,
                memory_recovered_bytes=self._stats.memory_recovered_bytes,
                last_cycle_time=self._stats.last_cycle_time,
                pause_count=self._stats.pause_count,
            )

    def get_memory_pressure(self) -> float:
        """获取当前内存压力值。"""
        return self._calculate_pressure()

    def pause(self) -> None:
        """暂停GC（在当前批次后）。"""
        with self._lock:
            if self._phase != GCPhase.IDLE:
                self._phase = GCPhase.PAUSED
                self._stats.phase = GCPhase.PAUSED
                _log.info("GC paused")

    def resume(self) -> None:
        """恢复已暂停的GC。"""
        with self._lock:
            if self._phase == GCPhase.PAUSED:
                if self._mark_queue or self._sweep_queue:
                    self._phase = GCPhase.MARKING if self._mark_queue else GCPhase.SWEEPING
                else:
                    self._phase = GCPhase.IDLE
                self._stats.phase = self._phase
                _log.info("GC resumed")

    def update_config(self, **kwargs: object) -> None:
        """更新GC配置参数。"""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                _log.debug("Updated GC config: %s = %s", key, value)

    def validate_internal_state(self) -> bool:
        """验证内部状态。"""
        return self.root.exists()
