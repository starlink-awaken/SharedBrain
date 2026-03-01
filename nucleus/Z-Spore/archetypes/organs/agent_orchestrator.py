"""
---
Type: Interface
Status: SCAFFOLD
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] ORCHESTRATOR_INTERFACE_ONLY"
---
"""
# 🎭 智能体编排器接口 (Agent Orchestrator Interface)
# 职责: 负责多智能体任务的拆解、指派与生命周期管理。

from abc import ABC, abstractmethod
from typing import Dict, Any, List

class IAgentOrchestrator(ABC):
    @abstractmethod
    def decompose_task(self, requirement: str) -> List[Dict[str, Any]]:
        """将宏观意图拆解为可执行的原子任务序列"""
        raise NotImplementedError

    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: List[str]) -> str:
        """根据任务需求撮合最佳 Worker 实例"""
        raise NotImplementedError

    @abstractmethod
    def track_session(self, session_id: str) -> Dict[str, Any]:
        """监控多步协作会话的实时进度"""
        raise NotImplementedError
