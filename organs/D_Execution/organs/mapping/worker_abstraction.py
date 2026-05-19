from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

# mypy: disable-error-code=override

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
Constraint: "[!!] WORKER_ABSTRACTION_V1"
Summary: 'Worker 抽象定义，统一 Worker 接口和状态管理'
Tags:
- worker
- abstraction
- interface
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

_log = logging.getLogger(__name__)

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

        def call(self, *args: object, **kwargs: object) -> dict[str, Any]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, value: str) -> None:
            self._status = value


class WorkerStatus(Enum):
    """Worker 状态枚举"""

    IDLE = "idle"  # 空闲，可接受任务
    BUSY = "busy"  # 忙碌，正在处理任务
    OFFLINE = "offline"  # 离线，不可用
    SUSPENDED = "suspended"  # 暂停，暂停接受新任务但保留状态
    ERROR = "error"  # 错误状态


@dataclass
class WorkerCapability:
    """Worker 能力描述"""

    capability: str  # 能力标识（通配符支持）
    confidence: float = 1.0  # 能力置信度 (0.0 - 1.0)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkerMetrics:
    """Worker 运行指标"""

    current_load: int = 0  # 当前负载（任务数）
    total_completed: int = 0  # 完成任务总数
    total_failed: int = 0  # 失败任务总数
    avg_response_time: float = 0.0  # 平均响应时间（秒）
    last_heartbeat: float = 0.0  # 最后心跳时间戳


class WorkerAbstract(BaseMembrane):
    """
    Worker 抽象基类
    所有 Worker 实现必须继承此类
    """

    def __init__(
        self,
        worker_id: str,
        instance_id: str,
        persona: str,
        capabilities: list[WorkerCapability],
        max_concurrency: int = 1,
        endpoint: str = "local",
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/mapping/worker_abstraction.py")
        self.worker_id = worker_id
        self.instance_id = instance_id
        self.persona = persona
        self.capabilities = capabilities
        self.max_concurrency = max_concurrency
        self.endpoint = endpoint
        self._status = WorkerStatus.IDLE
        self._metrics = WorkerMetrics()

    @property
    def status(self) -> WorkerStatus:
        """获取 Worker 状态"""
        return self._status

    @status.setter
    def status(self, value: WorkerStatus) -> None:
        """设置 Worker 状态"""
        self._status = value

    @property
    def metrics(self) -> WorkerMetrics:
        """获取 Worker 指标"""
        return self._metrics

    def can_accept_task(self) -> bool:
        """检查是否可以接受新任务"""
        if self._status not in (WorkerStatus.IDLE, WorkerStatus.BUSY):
            return False
        return self._metrics.current_load < self.max_concurrency

    def matches_capability(self, required_capability: str) -> bool:
        """检查是否匹配所需能力（支持通配符）"""
        import fnmatch

        for cap in self.capabilities:
            if fnmatch.fnmatch(cap.capability, required_capability):
                return cap.confidence > 0.5  # 置信度阈值
        return False

    def increment_load(self) -> None:
        """增加负载"""
        self._metrics.current_load += 1
        if self._metrics.current_load >= self.max_concurrency:
            self._status = WorkerStatus.BUSY

    def decrement_load(self) -> None:
        """减少负载"""
        self._metrics.current_load = max(0, self._metrics.current_load - 1)
        if self._metrics.current_load < self.max_concurrency and self._status == WorkerStatus.BUSY:
            self._status = WorkerStatus.IDLE

    def record_completion(self, success: bool, response_time: float) -> None:
        """记录任务完成"""
        self._metrics.total_completed += 1
        if success:
            # 更新平均响应时间
            n = self._metrics.total_completed
            self._metrics.avg_response_time = (
                self._metrics.avg_response_time * (n - 1) + response_time
            ) / n
        else:
            self._metrics.total_failed += 1

    def update_heartbeat(self, timestamp: float) -> None:
        """更新心跳时间"""
        self._metrics.last_heartbeat = timestamp
        if self._status == WorkerStatus.OFFLINE:
            self._status = WorkerStatus.IDLE

    def to_dict(self) -> dict[str, Any]:
        """转换为字典（用于序列化）"""
        return {
            "worker_id": self.worker_id,
            "instance_id": self.instance_id,
            "persona": self.persona,
            "capabilities": [
                {"capability": c.capability, "confidence": c.confidence, "metadata": c.metadata}
                for c in self.capabilities
            ],
            "max_concurrency": self.max_concurrency,
            "endpoint": self.endpoint,
            "status": self._status.value,
            "metrics": {
                "current_load": self._metrics.current_load,
                "total_completed": self._metrics.total_completed,
                "total_failed": self._metrics.total_failed,
                "avg_response_time": self._metrics.avg_response_time,
                "last_heartbeat": self._metrics.last_heartbeat,
            },
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkerAbstract:
        """从字典创建实例"""
        capabilities = [
            WorkerCapability(
                capability=c["capability"],
                confidence=c.get("confidence", 1.0),
                metadata=c.get("metadata", {}),
            )
            for c in data.get("capabilities", [])
        ]

        instance = cls(
            worker_id=data["worker_id"],
            instance_id=data["instance_id"],
            persona=data["persona"],
            capabilities=capabilities,
            max_concurrency=data.get("max_concurrency", 1),
            endpoint=data.get("endpoint", "local"),
        )

        # 设置状态
        instance._status = WorkerStatus(data.get("status", "idle"))

        # 设置指标
        metrics_data = data.get("metrics", {})
        instance._metrics = WorkerMetrics(
            current_load=metrics_data.get("current_load", 0),
            total_completed=metrics_data.get("total_completed", 0),
            total_failed=metrics_data.get("total_failed", 0),
            avg_response_time=metrics_data.get("avg_response_time", 0.0),
            last_heartbeat=metrics_data.get("last_heartbeat", 0.0),
        )

        return instance

    def __repr__(self) -> str:
        return f"Worker(id={self.worker_id}, status={self._status.value}, load={self._metrics.current_load}/{self.max_concurrency})"
