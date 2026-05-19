from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Quarantine patch executor - isolates suspicious components
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Quarantine Executor ≡ Module
# 内涵 ≝ {Quarantine, Executor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, QuarantineExecutor)}
# 功能 ⊢ {Quarantine_Executor, Init_Quarantine, Validate_Executor}
# =============================================================================



import asyncio
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from .base import BackupResult, ExecuteResult, PatchExecutor, RollbackResult


class QuarantineExecutor(PatchExecutor):
    """隔离执行器

    用于隔离可疑组件，阻止其网络流量和请求处理。

    Example:
        >>> executor = QuarantineExecutor()
        >>> result = await executor.execute({
        ...     "component": "agent_123",
        ...     "duration_s": 300,
        ...     "reason": "suspicious behavior detected"
        ... })
    """

    QUARANTINE_DIR = Path("data/quarantine")
    QUARANTINE_LIST_FILE = QUARANTINE_DIR / "quarantine_list.json"

    def __init__(self) -> None:
        super().__init__("quarantine")
        self.QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)
        self._quarantine_list: set[str] = set()
        self._load_quarantine_list()

    def _load_quarantine_list(self) -> None:
        """加载隔离列表"""
        try:
            if self.QUARANTINE_LIST_FILE.exists():
                with open(self.QUARANTINE_LIST_FILE) as f:
                    data = json.load(f)
                    self._quarantine_list = set(data.get("quarantined", []))
        except (OSError, json.JSONDecodeError, KeyError):
            self._quarantine_list = set()

    def _save_quarantine_list(self) -> None:
        """保存隔离列表"""
        try:
            with open(self.QUARANTINE_LIST_FILE, 'w') as f:
                json.dump({
                    "quarantined": list(self._quarantine_list),
                    "updated": datetime.now(UTC).isoformat()
                }, f, indent=2)
        except (OSError, TypeError):
            pass

    async def backup(self, action: dict[str, Any]) -> BackupResult:
        """备份组件状态"""
        try:
            component = action.get("component")
            if not component:
                return BackupResult(
                    success=False,
                    backup_id="",
                    error="No component specified"
                )

            # 记录当前隔离状态
            was_quarantined = component in self._quarantine_list

            backup_state = {
                "component": component,
                "was_quarantined": was_quarantined,
                "timestamp": datetime.now(UTC).isoformat()
            }

            backup_id = f"quarantine_{component}_{datetime.now(UTC).timestamp()}"

            return BackupResult(
                success=True,
                backup_id=backup_id,
                original_state=backup_state
            )

        except (ValueError, TypeError, KeyError) as e:
            return BackupResult(
                success=False,
                backup_id="",
                error=f"Quarantine backup failed: {str(e)}"
            )

    async def execute(self, action: dict[str, Any]) -> ExecuteResult:
        """隔离组件"""
        try:
            component = action.get("component")
            duration_s = action.get("duration_s", 300)
            reason = action.get("reason", "")

            if not component:
                return ExecuteResult(
                    success=False,
                    action_taken="quarantine",
                    error="Missing 'component' in action"
                )

            # 添加到隔离列表
            self._quarantine_list.add(component)
            self._save_quarantine_list()

            # 计算解隔离时间
            release_time = datetime.now(UTC) + timedelta(seconds=duration_s)

            # 创建隔离记录
            record_file = self.QUARANTINE_DIR / f"{component}.json"
            with open(record_file, 'w') as f:
                json.dump({
                    "component": component,
                    "quarantined_at": datetime.now(UTC).isoformat(),
                    "release_at": release_time.isoformat(),
                    "duration_s": duration_s,
                    "reason": reason,
                    "status": "quarantined"
                }, f, indent=2)

            # 执行隔离动作（阻止流量）
            await self._block_component(component)

            # 设置自动解隔离定时器
            asyncio.create_task(self._auto_release(component, duration_s))

            return ExecuteResult(
                success=True,
                action_taken=f"quarantined {component} for {duration_s}s",
                output=f"Component isolated until {release_time.isoformat()}"
            )

        except (OSError, ValueError, RuntimeError) as e:
            return ExecuteResult(
                success=False,
                action_taken="quarantine",
                error=f"Failed to quarantine: {str(e)}"
            )

    async def rollback(self, backup: BackupResult) -> RollbackResult:
        """解除隔离"""
        try:
            if not backup.success:
                return RollbackResult(
                    success=False,
                    rollback_id="",
                    error="Cannot rollback from failed backup"
                )

            original_state = backup.original_state
            component = original_state.get("component")
            was_quarantined = original_state.get("was_quarantined", False)

            if not was_quarantined and component in self._quarantine_list:
                # 解除隔离
                self._quarantine_list.discard(component)
                self._save_quarantine_list()

                # 移除隔离记录
                record_file = self.QUARANTINE_DIR / f"{component}.json"
                if record_file.exists():
                    record_file.unlink()

                # 恢复组件流量
                await self._unblock_component(component)

                return RollbackResult(
                    success=True,
                    rollback_id=backup.backup_id,
                    error=None
                )

            return RollbackResult(
                success=True,
                rollback_id=backup.backup_id,
                error="Component was already quarantined before"
            )

        except (OSError, ValueError, TypeError) as e:
            return RollbackResult(
                success=False,
                rollback_id=backup.backup_id,
                error=f"Rollback failed: {str(e)}"
            )

    async def _block_component(self, component: str) -> None:
        """阻止组件流量（实际隔离逻辑）"""
        # 这里可以集成防火墙规则、路由拦截等
        # 当前简化为标记隔离状态
        _log_quarantine_event(f"Blocking traffic for {component}")

    async def _unblock_component(self, component: str) -> None:
        """恢复组件流量"""
        _log_quarantine_event(f"Unblocking traffic for {component}")

    async def _auto_release(self, component: str, delay_s: int) -> None:
        """自动解隔离"""
        await asyncio.sleep(delay_s)

        if component in self._quarantine_list:
            self._quarantine_list.discard(component)
            self._save_quarantine_list()

            record_file = self.QUARANTINE_DIR / f"{component}.json"
            if record_file.exists():
                try:
                    with open(record_file) as f:
                        record = json.load(f)
                    record["status"] = "released"
                    record["released_at"] = datetime.now(UTC).isoformat()
                    with open(record_file, 'w') as f:
                        json.dump(record, f, indent=2)
                except (OSError, json.JSONDecodeError):
                    pass

            await self._unblock_component(component)
            _log_quarantine_event(f"Auto-released {component} after {delay_s}s")

    def is_quarantined(self, component: str) -> bool:
        """检查组件是否在隔离中"""
        return component in self._quarantine_list

    def get_quarantined_components(self) -> list[str]:
        """获取所有隔离中的组件"""
        return list(self._quarantine_list)


def _log_quarantine_event(message: str) -> None:
    """记录隔离事件"""
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"[Quarantine] {message}")
