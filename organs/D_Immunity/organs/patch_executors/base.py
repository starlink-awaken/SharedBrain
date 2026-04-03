"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Base class for patch executors with backup and rollback support
---
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class BackupResult:
    """备份结果"""
    success: bool
    backup_id: str
    backup_path: Optional[str] = None
    original_state: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: datetime = datetime.utcnow()


@dataclass
class ExecuteResult:
    """执行结果"""
    success: bool
    action_taken: str
    output: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = datetime.utcnow()


@dataclass
class RollbackResult:
    """回滚结果"""
    success: bool
    rollback_id: str
    error: Optional[str] = None
    timestamp: datetime = datetime.utcnow()


class PatchExecutor(ABC):
    """补丁执行器基类
    
    所有补丁执行器必须继承此类，实现备份、执行、回滚三个核心方法。
    
    Example:
        >>> executor = ConfigExecutor()
        >>> backup = await executor.backup({"key": "timeout", "value": 30})
        >>> result = await executor.execute({"key": "timeout", "value": 60})
        >>> if not result.success:
        ...     await executor.rollback(backup)
    """
    
    def __init__(self, executor_type: str):
        self.executor_type = executor_type
    
    @abstractmethod
    async def backup(self, action: Dict[str, Any]) -> BackupResult:
        """执行前备份
        
        Args:
            action: 将要执行的动作描述
            
        Returns:
            BackupResult: 备份结果，包含备份ID和原始状态
        """
        pass
    
    @abstractmethod
    async def execute(self, action: Dict[str, Any]) -> ExecuteResult:
        """执行补丁动作
        
        Args:
            action: 动作描述，包含具体的执行参数
            
        Returns:
            ExecuteResult: 执行结果
        """
        pass
    
    @abstractmethod
    async def rollback(self, backup: BackupResult) -> RollbackResult:
        """回滚到备份状态
        
        Args:
            backup: 备份时返回的 BackupResult
            
        Returns:
            RollbackResult: 回滚结果
        """
        pass
    
    async def execute_with_rollback(self, action: Dict[str, Any]) -> ExecuteResult:
        """执行补丁，失败自动回滚
        
        这是一个便捷方法，自动处理备份和回滚逻辑。
        
        Args:
            action: 动作描述
            
        Returns:
            ExecuteResult: 执行结果（成功或回滚后的失败）
        """
        backup = await self.backup(action)
        if not backup.success:
            return ExecuteResult(
                success=False,
                action_taken="backup_failed",
                error=f"Failed to create backup: {backup.error}"
            )
        
        try:
            result = await self.execute(action)
            if not result.success:
                # 执行失败，尝试回滚
                rollback_result = await self.rollback(backup)
                if not rollback_result.success:
                    result.error = f"{result.error}; Rollback also failed: {rollback_result.error}"
            return result
        except Exception as e:
            # 异常，尝试回滚
            rollback_result = await self.rollback(backup)
            error_msg = str(e)
            if not rollback_result.success:
                error_msg = f"{error_msg}; Rollback failed: {rollback_result.error}"
            return ExecuteResult(
                success=False,
                action_taken="exception",
                error=error_msg
            )
