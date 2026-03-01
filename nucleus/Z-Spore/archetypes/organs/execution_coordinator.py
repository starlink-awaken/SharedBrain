"""
---
Type: Interface
Status: SCAFFOLD
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/symphony_protocol.md
Layer: L3
Constraint: "[!!] COORDINATOR_INTERFACE_ONLY"
---
"""
# 🎼 执行协调器接口 (Execution Coordinator Interface)
# 职责: 负责跨 Agent、跨工具的 Symphony 4-Phase 流程同步与原子性保障。

from abc import ABC, abstractmethod
from typing import Dict, Any

class IExecutionCoordinator(ABC):
    @abstractmethod
    def coordinate_phase(self, phase: int, context: Dict[str, Any]) -> bool:
        """确保所有参与节点在指定阶段（如 Scaffolding）达成同步"""
        raise NotImplementedError

    @abstractmethod
    def rollback_execution(self, flow_id: str) -> bool:
        """当执行链条发生 Panic 时执行物理回滚"""
        raise NotImplementedError
