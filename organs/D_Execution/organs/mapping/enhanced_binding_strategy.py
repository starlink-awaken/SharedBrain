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
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum
from threading import Lock
from typing import TYPE_CHECKING, Any

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# EnhancedBindingStrategy ≡ Multi_Dimension_Binding
# 内涵 ≝ {Phase, Capability, Affinity, Load, History}
# 外延 ≝ {s | s ∈ D-Execution ∧ selects(s, Worker, Task)}
# 功能 ⊢ {ScoreWorkers, SelectBest, EnableLocking}
# =============================================================================

"""
---
Type: Infrastructure
Status: EXPERIMENTAL
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "[!!] NEW_COMPONENT"
Summary: '多维度绑定策略 - 综合考虑 Phase + 能力 + 负载 + 亲和性'
Tags:
- binding
- strategy
- symphony
- scoring
Authority: organs/D-Execution/AGENTS.md
---
"""

_log = logging.getLogger(__name__)

if TYPE_CHECKING:
    from .worker_abstraction import WorkerAbstract
    from .worker_abstraction import WorkerStatus as WorkerStatusEnum
else:
    try:
        from .worker_abstraction import WorkerAbstract
        from .worker_abstraction import WorkerStatus as WorkerStatusEnum
    except ImportError:

        class WorkerStatusEnum(Enum):
            OFFLINE = "offline"
            ERROR = "error"

        class WorkerAbstract:  # type: ignore[no-redef]
            pass


TaskContext = dict[str, Any]
WorkerList = list[WorkerAbstract]


@dataclass
class BindingWeights:
    """绑定权重配置"""

    phase_weight: float = 40.0
    capability_weight: float = 30.0
    affinity_weight: float = 15.0
    load_weight: float = 10.0
    history_weight: float = 5.0

    def to_dict(self) -> dict[str, float]:
        return {
            "phase_weight": self.phase_weight,
            "capability_weight": self.capability_weight,
            "affinity_weight": self.affinity_weight,
            "load_weight": self.load_weight,
            "history_weight": self.history_weight,
        }

    @classmethod
    def from_dict(cls, data: dict[str, float]) -> BindingWeights:
        return cls(**data)


@dataclass
class WorkerHistory:
    """Worker 历史表现"""

    worker_id: str
    total_tasks: int = 0
    successful_tasks: int = 0
    failed_tasks: int = 0
    avg_response_time: float = 0.0
    last_used: datetime | None = None

    @property
    def success_rate(self) -> float:
        if self.total_tasks == 0:
            return 0.5  # 默认中性
        return self.successful_tasks / self.total_tasks

    @property
    def avg_rating(self) -> float:
        # 基于成功率和响应时间的综合评分
        success_score = self.success_rate
        if self.avg_response_time > 0:
            # 响应时间越短越好，最大 10 秒
            time_score = max(0, 1.0 - (self.avg_response_time / 10.0))
        else:
            time_score = 0.5
        return (success_score + time_score) / 2

    def record_task(self, success: bool, response_time: float) -> None:
        self.total_tasks += 1
        if success:
            self.successful_tasks += 1
        else:
            self.failed_tasks += 1

        # 更新平均响应时间
        n = self.total_tasks
        self.avg_response_time = (self.avg_response_time * (n - 1) + response_time) / n
        self.last_used = datetime.now(UTC)


class BindingStrategy(ABC):
    """绑定策略抽象基类"""

    @abstractmethod
    def select_worker(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """选择 Worker"""
        pass

    @abstractmethod
    def should_rebind(
        self,
        role_id: str,
        current_worker: WorkerAbstract,
        task_context: TaskContext,
    ) -> bool:
        """判断是否需要重新绑定"""
        pass


class MultiDimensionBindingStrategy(BindingStrategy):
    """
    多维度绑定策略 - 综合考虑多个因素

    评分维度：
    1. Symphony Phase 匹配 (权重可配置)
    2. 能力匹配度
    3. 亲和性（历史绑定）
    4. 当前负载
    5. 历史表现
    """

    def __init__(
        self,
        weights: BindingWeights | None = None,
        enable_locking: bool = True,
    ) -> None:
        self.weights = weights or BindingWeights()
        self.enable_locking = enable_locking

        # Worker 锁（防止竞态）
        self._worker_locks: dict[str, Lock] = {}
        self._locks_lock = Lock()

        # 历史数据
        self._worker_history: dict[str, WorkerHistory] = {}
        self._history_lock = Lock()

        # 缓存
        self._score_cache: dict[str, tuple[float, datetime]] = {}
        self._cache_ttl = 60  # 秒

    def _get_worker_lock(self, worker_id: str) -> Lock:
        """获取 Worker 锁"""
        with self._locks_lock:
            if worker_id not in self._worker_locks:
                self._worker_locks[worker_id] = Lock()
            return self._worker_locks[worker_id]

    def _get_worker_history(self, worker_id: str) -> WorkerHistory:
        """获取 Worker 历史"""
        with self._history_lock:
            if worker_id not in self._worker_history:
                self._worker_history[worker_id] = WorkerHistory(worker_id=worker_id)
            return self._worker_history[worker_id]

    def score_worker(
        self,
        worker: WorkerAbstract,
        role_id: str,
        task_context: TaskContext,
    ) -> float:
        """计算 Worker 对任务的适配分数"""

        # 检查缓存
        cache_key = f"{worker.worker_id}:{role_id}:{task_context.get('task_id', '')}"
        if cache_key in self._score_cache:
            score, timestamp = self._score_cache[cache_key]
            if (datetime.now(UTC) - timestamp).total_seconds() < self._cache_ttl:
                return score

        total_score = 0.0

        # 1. Symphony Phase 匹配
        phase_score = self._score_phase_match(worker, task_context.get("symphony_phase", 1))
        total_score += phase_score * self.weights.phase_weight

        # 2. 能力匹配
        cap_score = self._score_capability_match(
            worker, task_context.get("required_capabilities", [])
        )
        total_score += cap_score * self.weights.capability_weight

        # 3. 亲和性
        affinity_score = self._score_affinity(worker, role_id)
        total_score += affinity_score * self.weights.affinity_weight

        # 4. 当前负载
        load_score = self._score_load(worker)
        total_score += load_score * self.weights.load_weight

        # 5. 历史表现
        history_score = self._score_history(worker)
        total_score += history_score * self.weights.history_weight

        # 缓存结果
        self._score_cache[cache_key] = (total_score, datetime.now(UTC))

        return total_score

    def _score_phase_match(
        self,
        worker: WorkerAbstract,
        required_phase: int,
    ) -> float:
        """计算 Phase 匹配分数"""
        # 从 worker metadata 获取 symphony_phase
        worker_phase = 0
        if hasattr(worker, "metadata"):
            worker_phase = worker.metadata.get("symphony_phase", 0)
        elif hasattr(worker, "persona"):
            # 尝试从 persona 推断
            persona = worker.persona.lower()
            if "anchoring" in persona or "theoretical" in persona:
                worker_phase = 1
            elif "scaffolding" in persona or "architect" in persona:
                worker_phase = 2
            elif "implementation" in persona or "constructor" in persona:
                worker_phase = 3
            elif "polishing" in persona or "scribe" in persona:
                worker_phase = 4

        if worker_phase == required_phase:
            return 1.0  # 完全匹配
        elif abs(worker_phase - required_phase) <= 1:
            return 0.5  # 相邻阶段
        else:
            return 0.0

    def _score_capability_match(
        self,
        worker: WorkerAbstract,
        required_capabilities: list[str],
    ) -> float:
        """计算能力匹配分数"""
        if not required_capabilities:
            return 1.0

        if not hasattr(worker, "capabilities"):
            return 0.5

        matches = 0
        for req_cap in required_capabilities:
            if worker.matches_capability(req_cap):
                matches += 1

        return matches / len(required_capabilities)

    def _score_affinity(
        self,
        worker: WorkerAbstract,
        role_id: str,
    ) -> float:
        """计算亲和性分数"""
        # 简化：基于 Worker ID 的某种一致性哈希
        # 实际应该基于历史绑定记录
        worker_id_hash = hash(worker.worker_id) % 100
        role_id_hash = hash(role_id) % 100

        # 越接近分数越高
        diff = abs(worker_id_hash - role_id_hash)
        return max(0, 1.0 - (diff / 100.0))

    def _score_load(self, worker: WorkerAbstract) -> float:
        """计算负载分数（负载越低分数越高）"""
        if not hasattr(worker, "metrics") or not hasattr(worker, "max_concurrency"):
            return 0.5

        current_load = worker.metrics.current_load
        max_concurrency = worker.max_concurrency

        if max_concurrency == 0:
            return 0.0

        return 1.0 - (float(current_load) / float(max_concurrency))

    def _score_history(self, worker: WorkerAbstract) -> float:
        """计算历史表现分数"""
        history = self._get_worker_history(worker.worker_id)
        return history.avg_rating

    def select_worker(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """选择最优 Worker"""
        if not available_workers:
            return None

        # 计算每个 Worker 的分数
        scored_workers: list[tuple[Any, float]] = []
        for worker in available_workers:
            # 检查是否可以接受任务
            if not worker.can_accept_task():
                continue

            # 可选：获取锁
            if self.enable_locking:
                lock = self._get_worker_lock(worker.worker_id)
                if not lock.acquire(blocking=False):
                    continue  # 被锁定，跳过

            try:
                score = self.score_worker(worker, role_id, task_context)
                scored_workers.append((worker, score))
            finally:
                if self.enable_locking:
                    lock.release()

        if not scored_workers:
            return None

        # 选择最高分
        scored_workers.sort(key=lambda x: x[1], reverse=True)
        return scored_workers[0][0]

    def should_rebind(
        self,
        role_id: str,
        current_worker: WorkerAbstract,
        task_context: TaskContext,
    ) -> bool:
        """判断是否需要重新绑定"""
        # Worker 离线
        if current_worker.status == WorkerStatusEnum.OFFLINE:
            return True

        # Worker 错误状态
        if current_worker.status == WorkerStatusEnum.ERROR:
            return True

        # 任务阶段变化
        required_phase = task_context.get("symphony_phase", 1)
        worker_phase = 0
        if hasattr(current_worker, "metadata"):
            worker_phase = current_worker.metadata.get("symphony_phase", 0)

        # 如果阶段完全不匹配，考虑切换
        if abs(worker_phase - required_phase) > 1:
            return True

        # 负载过高
        if current_worker.metrics.current_load >= current_worker.max_concurrency:
            return True

        return False

    def record_task_result(
        self,
        worker_id: str,
        success: bool,
        response_time: float,
    ) -> None:
        """记录任务结果（用于后续评分）"""
        history = self._get_worker_history(worker_id)
        history.record_task(success, response_time)

        # 清除相关缓存
        keys_to_remove = [k for k in self._score_cache if k.startswith(worker_id + ":")]
        for key in keys_to_remove:
            del self._score_cache[key]


# =============================================================================
# 智能绑定策略（带锁机制）
# =============================================================================


class SmartBindingStrategy(MultiDimensionBindingStrategy):
    """
    智能绑定策略 - 支持动态调整和锁机制
    """

    def __init__(
        self,
        weights: BindingWeights | None = None,
        enable_locking: bool = True,
    ) -> None:
        super().__init__(weights=weights, enable_locking=enable_locking)

        # 角色绑定历史
        self._role_bindings: dict[str, str] = {}  # role_id -> worker_id
        self._bindings_lock = Lock()

    def acquire_worker(
        self,
        worker_id: str,
        timeout: float = 5.0,
    ) -> bool:
        """获取 Worker 锁"""
        lock = self._get_worker_lock(worker_id)
        return lock.acquire(timeout=timeout)

    def release_worker(self, worker_id: str) -> None:
        """释放 Worker 锁"""
        lock = self._get_worker_lock(worker_id)
        try:
            lock.release()
        except RuntimeError:
            pass  # 锁未持有

    def select_worker(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """选择最优 Worker（带锁）"""

        # 决定使用哪种策略
        strategy = self._determine_strategy(role_id, task_context)

        if strategy == "long_term":
            return self._select_long_term(role_id, task_context, available_workers)
        elif strategy == "on_demand":
            return self._select_on_demand(role_id, task_context, available_workers)
        else:
            return self._select_hybrid(role_id, task_context, available_workers)

    def _determine_strategy(
        self,
        role_id: str,
        task_context: TaskContext,
    ) -> str:
        """决定绑定策略"""
        symphony_phase = task_context.get("symphony_phase", 1)
        priority = task_context.get("priority", 5)
        budget_eu = task_context.get("budget_eu", 100.0)

        # 基于任务特性决定
        if symphony_phase in [1, 2]:  # 锚定、脚手架阶段
            return "long_term"  # 需要上下文连续性
        elif priority <= 2:  # 高优先级任务
            return "long_term"  # 保证稳定性
        elif budget_eu < 10:  # 小任务
            return "on_demand"  # 快速完成
        else:
            return "hybrid"

    def _select_long_term(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """长期绑定：优先选择之前绑定的 Worker"""

        with self._bindings_lock:
            previous_worker_id = self._role_bindings.get(role_id)

        if previous_worker_id:
            # 找到之前绑定的 Worker
            for worker in available_workers:
                if worker.worker_id == previous_worker_id:
                    if worker.can_accept_task():
                        return worker

        # 没有历史绑定，使用多维度选择
        return super().select_worker(role_id, task_context, available_workers)

    def _select_on_demand(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """按需绑定：每次都重新选择"""
        return super().select_worker(role_id, task_context, available_workers)

    def _select_hybrid(
        self,
        role_id: str,
        task_context: TaskContext,
        available_workers: WorkerList,
    ) -> WorkerAbstract | None:
        """混合策略：优先长期但允许切换"""
        return super().select_worker(role_id, task_context, available_workers)

    def bind_worker(self, role_id: str, worker_id: str) -> None:
        """记录绑定关系"""
        with self._bindings_lock:
            self._role_bindings[role_id] = worker_id

    def unbind_worker(self, role_id: str) -> None:
        """解除绑定关系"""
        with self._bindings_lock:
            self._role_bindings.pop(role_id, None)
