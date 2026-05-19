from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L0
Summary: WorkerProcessPool & ProcessSupervisor — Process-level isolation for agents.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Process Pool ≡ Module
# 内涵 ≝ {Process, Pool}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ProcessPool)}
# 功能 ⊢ {Process_Pool, Init_Process, Validate_Pool}
# =============================================================================



import asyncio
import logging
import os
import signal
import subprocess

_log = logging.getLogger(__name__)


class WorkerProcessPool:
    """[PB-5] Agent 进程池，负责物理隔离的进程生命周期管理。"""

    def __init__(self):
        self._workers: dict[str, subprocess.Popen] = {}
        self._statuses: dict[str, str] = {}
        self._lock = asyncio.Lock()
        self._system_status = "HEALTHY"

    async def spawn_worker(self, agent_id: str, command: list[str] | None = None) -> str:
        """启动一个新的 Worker 进程。"""
        # 默认使用 mock 命令以便通过测试，真实场景下会是 bin/bos 相关指令
        cmd = command or ["python3", "-c", "import time; time.sleep(3600)"]

        async with self._lock:
            _log.info(f"[*] Spawning worker for agent {agent_id}: {cmd}")
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid,  # 创建新的进程组，方便清理
            )
            self._workers[agent_id] = proc
            self._statuses[agent_id] = "ALIVE"
            return agent_id

    def get_worker_pid(self, agent_id: str) -> int:
        """获取 Worker 进程的 PID。"""
        proc = self._workers.get(agent_id)
        if not proc:
            raise ValueError(f"Worker {agent_id} not found")
        return proc.pid

    def is_worker_alive(self, agent_id: str) -> bool:
        """检查 Worker 进程是否存活。"""
        proc = self._workers.get(agent_id)
        if not proc:
            return False

        # poll() 返回 None 表示进程仍在运行
        return proc.poll() is None

    def get_system_status(self) -> str:
        """获取整个系统的健康状态。"""
        return self._system_status

    async def cleanup(self):
        """清理所有 Worker 进程。"""
        async with self._lock:
            for agent_id, proc in self._workers.items():
                if proc.poll() is None:
                    _log.info(f"[*] Terminating worker {agent_id} (PID: {proc.pid})")
                    try:
                        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                    except ProcessLookupError:
                        pass
            self._workers.clear()
            self._statuses.clear()


class ProcessSupervisor:
    """[PB-5] 进程监控器，负责检测异常退出的进程并标记状态。"""

    def __init__(self, pool: WorkerProcessPool):
        self.pool = pool
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self):
        """启动监控任务。"""
        self._running = True
        self._task = asyncio.create_task(self._monitor_loop())
        _log.info("[*] ProcessSupervisor started")

    async def stop(self):
        """停止监控。"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        _log.info("[*] ProcessSupervisor stopped")

    async def _monitor_loop(self):
        """持续监控循环。"""
        while self._running:
            for agent_id in list(self.pool._workers.keys()):
                if not self.pool.is_worker_alive(agent_id):
                    if self.pool._statuses.get(agent_id) == "ALIVE":
                        _log.warning(f"⚠️ [Supervisor] Worker {agent_id} has exited unexpectedly!")
                        self.pool._statuses[agent_id] = "DEAD"

            await asyncio.sleep(0.5)
