from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# TaskContext ≡ Task_Context
# 内涵 ≝ {task_id, phase, capabilities, priority, budget}
# 外延 ≝ {t | t ∈ D-Execution ∧ describes(t, Task)}
# 功能 ⊢ {DescribeTask, EnableScheduling, EnableBinding}
# =============================================================================

"""
---
Type: Infrastructure
Status: EXPERIMENTAL
Version: 1.0.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] NEW_COMPONENT"
Summary: '任务上下文 - 完整的任务描述，用于绑定和执行'
Tags:
- task
- context
- symphony
- scheduling
Authority: organs/D-Execution/AGENTS.md
---
"""

_log = logging.getLogger(__name__)


class TaskType(Enum):
    """任务类型"""

    ANCHORING = "anchoring"  # 锚定
    SCAFFOLDING = "scaffolding"  # 脚手架
    IMPLEMENTATION = "implementation"  # 实现
    POLISHING = "polishing"  # 打磨
    AD_HOC = "ad_hoc"  # 临时任务


class TaskPriority(Enum):
    """任务优先级"""

    CRITICAL = 1  # 最高
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    IDLE = 5


class TaskStatus(Enum):
    """任务状态"""

    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TaskConstraints:
    """任务约束"""

    max_retries: int = 3
    timeout_seconds: float = 300.0
    required_tools: list[str] = field(default_factory=list)
    forbidden_tools: list[str] = field(default_factory=list)
    environment: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskContext:
    """
    任务上下文 - 完整的任务描述

    用于：
    1. Worker 绑定决策
    2. 资源分配
    3. 执行跟踪
    4. 审计记录
    """

    task_id: str
    task_type: str  # TaskType value
    symphony_phase: int  # 1-4

    required_capabilities: list[str] = field(default_factory=list)
    priority: int = 3  # 1-5 (1=highest)
    budget_eu: float = 100.0
    deadline: datetime | None = None
    constraints: TaskConstraints = field(default_factory=TaskConstraints)
    parent_task_id: str | None = None

    # 运行时字段（不参与持久化）
    _status: TaskStatus = TaskStatus.PENDING
    _assigned_worker: str | None = None
    _started_at: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "symphony_phase": self.symphony_phase,
            "required_capabilities": self.required_capabilities,
            "priority": self.priority,
            "budget_eu": self.budget_eu,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "constraints": {
                "max_retries": self.constraints.max_retries,
                "timeout_seconds": self.constraints.timeout_seconds,
                "required_tools": self.constraints.required_tools,
                "forbidden_tools": self.constraints.forbidden_tools,
                "environment": self.constraints.environment,
                "metadata": self.constraints.metadata,
            },
            "parent_task_id": self.parent_task_id,
            "status": self._status.value,
            "assigned_worker": self._assigned_worker,
            "started_at": self._started_at.isoformat() if self._started_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskContext:
        deadline = data.get("deadline")
        if deadline:
            if deadline.endswith("Z"):
                deadline = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
            else:
                deadline = datetime.fromisoformat(deadline)

        started_at = data.get("started_at")
        if started_at:
            if started_at.endswith("Z"):
                started_at = datetime.fromisoformat(started_at.replace("Z", "+00:00"))
            else:
                started_at = datetime.fromisoformat(started_at)

        constraints_data = data.get("constraints", {})
        constraints = TaskConstraints(
            max_retries=constraints_data.get("max_retries", 3),
            timeout_seconds=constraints_data.get("timeout_seconds", 300.0),
            required_tools=constraints_data.get("required_tools", []),
            forbidden_tools=constraints_data.get("forbidden_tools", []),
            environment=constraints_data.get("environment", {}),
            metadata=constraints_data.get("metadata", {}),
        )

        instance = cls(
            task_id=data["task_id"],
            task_type=data["task_type"],
            symphony_phase=data["symphony_phase"],
            required_capabilities=data.get("required_capabilities", []),
            priority=data.get("priority", 3),
            budget_eu=data.get("budget_eu", 100.0),
            deadline=deadline,
            constraints=constraints,
            parent_task_id=data.get("parent_task_id"),
        )

        # 运行时字段
        if "status" in data:
            instance._status = TaskStatus(data["status"])
        if "assigned_worker" in data:
            instance._assigned_worker = data["assigned_worker"]
        instance._started_at = started_at

        return instance

    @property
    def status(self) -> TaskStatus:
        return self._status

    @status.setter
    def status(self, value: TaskStatus) -> None:
        self._status = value

    @property
    def assigned_worker(self) -> str | None:
        return self._assigned_worker

    @assigned_worker.setter
    def assigned_worker(self, value: str | None) -> None:
        self._assigned_worker = value
        if value and not self._started_at:
            self._started_at = datetime.now(UTC)

    def is_high_priority(self) -> bool:
        """是否为高优先级任务"""
        return self.priority <= 2

    def is_expensive(self) -> bool:
        """是否为高预算任务"""
        return self.budget_eu >= 50.0

    def is_symphony_task(self) -> bool:
        """是否为 Symphony 协议任务"""
        return self.symphony_phase in [1, 2, 3, 4]


# =============================================================================
# 便捷构造函数
# =============================================================================


def create_symphony_task(
    task_id: str,
    phase: int,
    capabilities: list[str],
    priority: int = 3,
    budget_eu: float = 100.0,
) -> TaskContext:
    """
    创建 Symphony 协议任务

    Args:
        task_id: 任务 ID
        phase: Symphony 阶段 (1-4)
        capabilities: 所需能力列表
        priority: 优先级 (1-5)
        budget_eu: 预算 EU

    Returns:
        TaskContext 实例
    """
    phase_task_types = {
        1: TaskType.ANCHORING.value,
        2: TaskType.SCAFFOLDING.value,
        3: TaskType.IMPLEMENTATION.value,
        4: TaskType.POLISHING.value,
    }

    return TaskContext(
        task_id=task_id,
        task_type=phase_task_types.get(phase, TaskType.AD_HOC.value),
        symphony_phase=phase,
        required_capabilities=capabilities,
        priority=priority,
        budget_eu=budget_eu,
    )
