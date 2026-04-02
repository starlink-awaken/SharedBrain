"""---
Type: HarvestScheduler
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [harvest, scheduler, governance, data]
---"""
"""数据收集调度器模块 - 管理信息收集任务的调度"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class HarvestTask:
    task_id: str
    source: str
    query: str
    status: TaskStatus
    priority: int
    scheduled_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None


class HarvestScheduler:
    """数据收集调度器"""
    
    def __init__(self):
        self._tasks: Dict[str, HarvestTask] = {}
        self._queue: List[str] = []
    
    def schedule_task(self, task: HarvestTask) -> bool:
        """调度任务"""
        self._tasks[task.task_id] = task
        # 按优先级插入队列
        inserted = False
        for i, tid in enumerate(self._queue):
            if self._tasks[tid].priority < task.priority:
                self._queue.insert(i, task.task_id)
                inserted = True
                break
        if not inserted:
            self._queue.append(task.task_id)
        return True
    
    def get_next_task(self) -> Optional[HarvestTask]:
        """获取下一个待处理任务"""
        while self._queue:
            tid = self._queue.pop(0)
            task = self._tasks.get(tid)
            if task and task.status == TaskStatus.PENDING:
                return task
        return None
    
    def update_task_status(
        self,
        task_id: str,
        status: TaskStatus,
        result: Optional[Dict[str, Any]] = None
    ) -> bool:
        """更新任务状态"""
        if task_id in self._tasks:
            self._tasks[task_id].status = status
            if result:
                self._tasks[task_id].result = result
            if status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                self._tasks[task_id].completed_at = datetime.utcnow()
            return True
        return False
    
    def get_task_history(self, source: Optional[str] = None) -> List[HarvestTask]:
        """获取任务历史"""
        tasks = list(self._tasks.values())
        if source:
            tasks = [t for t in tasks if t.source == source]
        return sorted(tasks, key=lambda t: t.scheduled_at, reverse=True)
