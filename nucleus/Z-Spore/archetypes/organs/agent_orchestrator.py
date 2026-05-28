"""

---

Type: Interface

Status: ACTIVE

Version: 1.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] ORCHESTRATOR_INTERFACE_ONLY"

Summary: 'IAgentOrchestrator ABC and AgentOrchestratorProxy for multi-agent task decomposition'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🎭 智能体编排器接口 (Agent Orchestrator Interface)
# 职责: 负责多智能体任务的拆解、指派与生命周期管理。
import logging
import re
import uuid
from abc import ABC, abstractmethod
from typing import Any

_log = logging.getLogger(__name__)

__all__ = ["IAgentOrchestrator", "AgentOrchestratorProxy"]


class IAgentOrchestrator(ABC):
    """Abstract base class for multi-agent task orchestration."""

    @abstractmethod
    def decompose_task(self, requirement: str) -> list[dict[str, Any]]:
        """将宏观意图拆解为可执行的原子任务序列"""
        ...

    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: list[str]) -> str:
        """根据任务需求撮合最佳 Worker 实例"""
        ...

    @abstractmethod
    def track_session(self, session_id: str) -> dict[str, Any]:
        """监控多步协作会话的实时进度"""
        ...


class AgentOrchestratorProxy(IAgentOrchestrator):
    """
    IAgentOrchestrator 的轻量代理实现。

    - decompose_task: 将需求拆成 [{"task_id": ..., "description": ...}] 序列（NLP 拆解）。
    - assign_worker: 通过 SynapseRegistry capability 匹配最佳 worker。
    - track_session: 追踪内存中的会话状态。
    """

    def __init__(self, synapse_registry=None, synapse_router=None):
        self._registry = synapse_registry
        self._router = synapse_router
        self._sessions: dict[str, dict[str, Any]] = {}

    def decompose_task(self, requirement: str) -> list[dict[str, Any]]:
        """基于规则的任务拆解，替换简单分号切割。"""
        # 先按分号/句号/换行分割
        parts = re.split(r"[;。；\n]+", requirement)
        tasks = [p.strip() for p in parts if p.strip()]
        # 如果没有分割到多个，尝试按逻辑连接词再切
        _LOGIC_CONNECTORS = r"然后|接着|之后|并且|同时|and\b|then\b|after\b|also\b"
        if len(tasks) <= 1:
            logic_split = re.split(
                rf"({_LOGIC_CONNECTORS})",
                requirement,
                flags=re.IGNORECASE,
            )
            tasks = [
                p.strip()
                for p in logic_split
                if p.strip()
                and not re.fullmatch(
                    _LOGIC_CONNECTORS,
                    p.strip(),
                    re.IGNORECASE,
                )
            ]
        if not tasks:
            tasks = [requirement]
        result = [
            {"task_id": str(uuid.uuid4()), "description": s, "status": "pending"} for s in tasks
        ]
        _log.debug("decompose_task → %d subtasks", len(result))
        return result

    def assign_worker(self, task_id: str, capabilities: list[str]) -> str:
        """通过 SynapseRegistry 发现满足能力要求的 Worker。"""
        if self._registry is not None:
            try:
                records = self._registry.discover(required_capabilities=capabilities)
                if records:
                    worker_id = records[0].synapse_id
                    _log.debug("assign_worker task=%s → %s", task_id, worker_id)
                    return worker_id
            except Exception as exc:  # noqa: BLE001 — dynamic registry discovery; synapse implementations may raise any exception
                _log.warning("Registry discovery failed for task %s: %s", task_id, exc)
        _log.warning("No worker found for task=%s caps=%s", task_id, capabilities)
        return ""

    def track_session(self, session_id: str) -> dict[str, Any]:
        """返回会话进度快照；如未找到返回 not_found。"""
        return self._sessions.get(session_id, {"session_id": session_id, "status": "not_found"})

    def create_session(self, tasks: list[dict[str, Any]]) -> str:
        """辅助方法：创建新会话并返回 session_id。"""
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = {
            "session_id": session_id,
            "tasks": tasks,
            "status": "running",
            "completed": 0,
            "total": len(tasks),
        }
        return session_id
