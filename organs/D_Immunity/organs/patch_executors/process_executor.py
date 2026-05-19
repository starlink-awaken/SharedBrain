from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Process patch executor - restarts components and processes
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Process Executor ≡ Module
# 内涵 ≝ {Process, Executor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ProcessExecutor)}
# 功能 ⊢ {Process_Executor, Init_Process, Validate_Executor}
# =============================================================================



import asyncio
import os
import signal
from datetime import UTC, datetime
from typing import Any

import psutil

from .base import BackupResult, ExecuteResult, PatchExecutor, RollbackResult


class ProcessExecutor(PatchExecutor):
    """进程执行器

    用于重启系统组件和进程，支持优雅重启和强制终止。

    Example:
        >>> executor = ProcessExecutor()
        >>> result = await executor.execute({
        ...     "component": "D-Memory",
        ...     "signal": "SIGTERM",
        ...     "graceful_timeout": 30
        ... })
    """

    def __init__(self) -> None:
        super().__init__("restart")
        self._process_registry: dict[str, dict[str, Any]] = {}

    async def backup(self, action: dict[str, Any]) -> BackupResult:
        """备份进程状态"""
        try:
            component = action.get("component")
            process_name = action.get("process_name") or component

            if not process_name:
                return BackupResult(
                    success=False,
                    backup_id="",
                    error="No component or process_name specified"
                )

            # 查找进程
            processes = self._find_processes(process_name)

            backup_state = {
                "component": component,
                "process_name": process_name,
                "processes": [],
                "timestamp": datetime.now(UTC).isoformat()
            }

            for proc in processes:
                try:
                    pinfo = proc.as_dict(attrs=['pid', 'name', 'cmdline', 'create_time'])
                    backup_state["processes"].append(pinfo)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

            backup_id = f"proc_{process_name}_{datetime.now(UTC).timestamp()}"

            return BackupResult(
                success=True,
                backup_id=backup_id,
                original_state=backup_state
            )

        except (OSError, ValueError, RuntimeError) as e:
            return BackupResult(
                success=False,
                backup_id="",
                error=f"Process backup failed: {str(e)}"
            )

    async def execute(self, action: dict[str, Any]) -> ExecuteResult:
        """重启进程/组件"""
        try:
            component = action.get("component")
            process_name = action.get("process_name") or component
            signal_type = action.get("signal", "SIGTERM")
            graceful_timeout = action.get("graceful_timeout", 30)
            restart_command = action.get("restart_command")

            if not process_name:
                return ExecuteResult(
                    success=False,
                    action_taken="restart",
                    error="Missing 'component' or 'process_name' in action"
                )

            # 查找进程
            processes = self._find_processes(process_name)

            if not processes:
                # 进程不存在，尝试启动
                if restart_command:
                    return await self._start_process(process_name, restart_command)
                else:
                    return ExecuteResult(
                        success=True,
                        action_taken=f"process {process_name} not found, nothing to restart",
                        output="No running process found"
                    )

            # 发送信号终止进程
            killed_pids = []
            for proc in processes:
                try:
                    pid = proc.pid

                    if signal_type == "SIGTERM":
                        proc.terminate()
                    elif signal_type == "SIGKILL":
                        proc.kill()
                    else:
                        # 发送指定信号
                        os.kill(pid, getattr(signal, signal_type, signal.SIGTERM))

                    killed_pids.append(pid)

                except (psutil.NoSuchProcess, psutil.AccessDenied, ProcessLookupError):
                    pass

            # 等待进程终止
            if killed_pids:
                await self._wait_for_termination(killed_pids, graceful_timeout)

            # 如果有重启命令，启动新进程
            if restart_command:
                start_result = await self._start_process(process_name, restart_command)
                if not start_result.success:
                    return start_result

            return ExecuteResult(
                success=True,
                action_taken=f"restarted {process_name} (signal: {signal_type})",
                output=f"Killed PIDs: {killed_pids}"
            )

        except (OSError, ValueError, RuntimeError) as e:
            return ExecuteResult(
                success=False,
                action_taken="restart",
                error=f"Failed to restart process: {str(e)}"
            )

    async def rollback(self, backup: BackupResult) -> RollbackResult:
        """回滚进程状态（尝试重新启动）"""
        try:
            if not backup.success:
                return RollbackResult(
                    success=False,
                    rollback_id="",
                    error="Cannot rollback from failed backup"
                )

            original_state = backup.original_state
            processes = original_state.get("processes", [])

            # 尝试重新启动之前的进程
            restarted = []
            failed = []

            for proc_info in processes:
                cmdline = proc_info.get("cmdline")
                if cmdline and len(cmdline) > 0:
                    try:
                        # 使用原始命令行重启
                        await self._start_process(
                            proc_info.get("name", "unknown"),
                            " ".join(cmdline) if isinstance(cmdline, list) else cmdline
                        )
                        restarted.append(proc_info.get("pid"))
                    except (OSError, ValueError, RuntimeError) as e:
                        failed.append(f"{proc_info.get('pid')}: {str(e)}")

            success = len(restarted) > 0 or len(processes) == 0

            return RollbackResult(
                success=success,
                rollback_id=backup.backup_id,
                error=f"Failed to restart: {failed}" if failed else None
            )

        except (OSError, ValueError, RuntimeError) as e:
            return RollbackResult(
                success=False,
                rollback_id=backup.backup_id,
                error=f"Rollback failed: {str(e)}"
            )

    def _find_processes(self, name: str) -> list[psutil.Process]:
        """查找匹配的进程"""
        matches = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                proc_name = proc.info.get('name', '')
                cmdline = proc.info.get('cmdline', [])

                # 匹配进程名或命令行
                if name.lower() in proc_name.lower():
                    matches.append(proc)
                elif cmdline:
                    cmd_str = " ".join(cmdline) if isinstance(cmdline, list) else cmdline
                    if name.lower() in cmd_str.lower():
                        matches.append(proc)

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return matches

    async def _wait_for_termination(self, pids: list[int], timeout: int) -> None:
        """等待进程终止"""
        start_time = asyncio.get_event_loop().time()

        while True:
            all_terminated = True
            for pid in pids:
                try:
                    proc = psutil.Process(pid)
                    if proc.is_running():
                        all_terminated = False
                        break
                except psutil.NoSuchProcess:
                    pass

            if all_terminated:
                break

            if asyncio.get_event_loop().time() - start_time > timeout:
                # 超时，强制终止
                for pid in pids:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except (ProcessLookupError, PermissionError):
                        pass
                break

            await asyncio.sleep(0.5)

    async def _start_process(self, name: str, command: str) -> ExecuteResult:
        """启动新进程"""
        try:
            # 使用异步方式启动进程
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            # 短暂等待检查是否立即失败
            try:
                await asyncio.wait_for(proc.wait(), timeout=2.0)
                # 进程立即退出
                if proc.returncode != 0:
                    stderr = await proc.stderr.read() if proc.stderr else b""
                    return ExecuteResult(
                        success=False,
                        action_taken=f"start {name}",
                        error=f"Process exited immediately: {stderr.decode()}"
                    )
            except TimeoutError:
                # 进程仍在运行，视为成功
                pass

            return ExecuteResult(
                success=True,
                action_taken=f"started {name}",
                output=f"Process started with PID: {proc.pid}"
            )

        except (OSError, ValueError, RuntimeError) as e:
            return ExecuteResult(
                success=False,
                action_taken=f"start {name}",
                error=f"Failed to start process: {str(e)}"
            )
