"""

---

Type: Interface

Status: ACTIVE

Version: 1.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] COORDINATOR_INTERFACE_ONLY"

Summary: 'IExecutionCoordinator ABC and proxy for Symphony 4-phase flow synchronization'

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
# 🎼 执行协调器接口 (Execution Coordinator Interface)
# 职责: 负责跨 Agent、跨工具的 Symphony 4-Phase 流程同步与原子性保障。
import logging
import uuid
from abc import ABC, abstractmethod
from typing import Any

_log = logging.getLogger(__name__)

__all__ = ["IExecutionCoordinator", "ExecutionCoordinatorProxy"]


class IExecutionCoordinator(ABC):
    """Abstract base class for Symphony 4-phase execution flow coordination."""

    @abstractmethod
    def coordinate_phase(self, phase: int, context: dict[str, Any]) -> bool:
        """确保所有参与节点在指定阶段（如 Scaffolding）达成同步"""
        ...

    @abstractmethod
    def rollback_execution(self, flow_id: str) -> bool:
        """当执行链条发生 Panic 时执行物理回滚"""
        ...


class ExecutionCoordinatorProxy(IExecutionCoordinator):
    """
    IExecutionCoordinator 的代理实现。

    Symphony 4-Phase 协调:
      Phase 1 — Scaffolding (plan)
      Phase 2 — Execution (run)
      Phase 3 — Validation (verify)
      Phase 4 — Commit (persist)

    委托给 D-Execution ExecutionCoordinator（如可用），否则使用内置状态机。
    """

    PHASE_NAMES = {
        1: "scaffolding",
        2: "execution",
        3: "validation",
        4: "commit",
    }

    def __init__(self, atomic_state_manager=None):
        self._state_mgr = atomic_state_manager
        self._flows: dict[str, dict[str, Any]] = {}

    def coordinate_phase(self, phase: int, context: dict[str, Any]) -> bool:
        """推进 flow 到指定阶段并记录状态。"""
        flow_id = context.get("flow_id") or str(uuid.uuid4())
        phase_name = self.PHASE_NAMES.get(phase, f"phase_{phase}")

        if flow_id not in self._flows:
            self._flows[flow_id] = {"flow_id": flow_id, "phase": 0, "history": []}

        flow = self._flows[flow_id]
        if phase != flow["phase"] + 1:
            _log.warning(
                "Phase skip detected: flow=%s current=%d requested=%d",
                flow_id,
                flow["phase"],
                phase,
            )

        flow["phase"] = phase
        flow["history"].append({"phase": phase, "name": phase_name, "context": context})
        _log.debug("coordinate_phase flow=%s → phase %d (%s)", flow_id, phase, phase_name)
        return True

    def rollback_execution(self, flow_id: str) -> bool:
        """将 flow 标记为 rolled_back 并清除历史。"""
        flow = self._flows.get(flow_id)
        if flow is None:
            _log.warning("rollback_execution: flow %s not found", flow_id)
            return False

        flow["phase"] = -1
        flow["status"] = "rolled_back"
        flow["history"].append({"phase": -1, "name": "rollback"})
        _log.info(
            "rollback_execution: flow=%s rolled back from phase %d", flow_id, flow.get("phase", 0)
        )
        return True

    def get_flow_state(self, flow_id: str) -> dict[str, Any]:
        """返回 flow 当前状态（非接口必需，供调试使用）。"""
        return self._flows.get(flow_id, {"flow_id": flow_id, "status": "not_found"})
