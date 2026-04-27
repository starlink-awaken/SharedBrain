from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Protocol

from .worker_abstraction import WorkerAbstract, WorkerStatus


class _RoleTypeLike(Protocol):
    value: str


class RoleProfile(Protocol):
    role_id: str
    type: _RoleTypeLike


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/organs/mapping/binding_strategies.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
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


class BindingStrategy(ABC):
    """绑定策略抽象基类"""

    @abstractmethod
    def select_worker(
        self, role_profile: RoleProfile, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None:
        """选择 Worker"""
        pass

    @abstractmethod
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool:
        """判断是否需要重新绑定"""
        pass


class OnDemandBinding(BindingStrategy):
    """按需绑定策略 - 每次任务都重新分配"""

    def select_worker(
        self, role_profile: RoleProfile, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None:
        """选择负载最低的 Worker"""
        if not available_workers:
            return None

        # available_workers 预期已按负载排序
        return available_workers[0]

    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool:
        """每次任务后都重新绑定"""
        return True


class LongTermBinding(BindingStrategy):
    """长期绑定策略 - 角色长期绑定到同一个 Worker"""

    def __init__(self) -> None:
        self._bindings: dict[str, str] = {}  # role_id -> worker_id

    def select_worker(
        self, role_profile: RoleProfile, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None:
        """优先选择之前绑定的 Worker"""
        role_id = role_profile.role_id

        # 检查是否有历史绑定
        if role_id in self._bindings:
            worker_id = self._bindings[role_id]
            for worker in available_workers:
                if worker.worker_id == worker_id:
                    return worker

        # 没有历史绑定，选择负载最低的
        if available_workers:
            selected = available_workers[0]
            self._bindings[role_id] = selected.worker_id
            return selected

        return None

    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool:
        """只有在 Worker 不可用时才重新绑定"""
        return current_worker.status == WorkerStatus.OFFLINE


class HybridBinding(BindingStrategy):
    """混合策略 - 核心角色长期绑定，临时角色按需分配"""

    def __init__(self, core_role_types: list[str]) -> None:
        self.core_role_types = core_role_types
        self.long_term = LongTermBinding()
        self.on_demand = OnDemandBinding()

    def select_worker(
        self, role_profile: RoleProfile, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None:
        """根据角色类型选择策略"""
        if role_profile.type.value in self.core_role_types:
            return self.long_term.select_worker(role_profile, available_workers)
        else:
            return self.on_demand.select_worker(role_profile, available_workers)

    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool:
        # This needs access to role_profile, so it's a bit simplified here
        return current_worker.status == WorkerStatus.OFFLINE
