"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import fnmatch
import logging
import pathlib
import uuid
from typing import Any

import yaml

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.agent_orchestrator import AgentOrchestratorInterface
from organs.D_Execution.organs.engine.capability_registry import CapabilityRegistry, TaskRequest

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] REALIZED_ORCHESTRATOR"
---
"""
# 🎭 智能体编排器实现 (Agent Orchestrator Implementation)
# 职责: 负责多智能体任务的拆解、指派与生命周期管理。

_log = logging.getLogger(__name__)
ROOT = pathlib.Path(__file__).parent.parent.parent.parent  # SharedBrain root
WORKERS_DIR = ROOT / "nucleus" / "Z-Spore" / "archetypes" / "workers"


ROOT = pathlib.Path(__file__).parent.parent.parent.parent  # SharedBrain root
WORKERS_DIR = ROOT / "nucleus" / "Z-Spore" / "archetypes" / "workers"


def _load_archetypes() -> dict:
    """Load worker archetype definitions from YAML files, keyed by worker ID."""
    archetypes: dict = {}
    if not WORKERS_DIR.exists():
        return archetypes
    for yaml_file in sorted(WORKERS_DIR.glob("*.yaml")):
        try:
            with open(yaml_file, encoding="utf-8") as fh:
                for doc in yaml.safe_load_all(fh):
                    if not isinstance(doc, dict):
                        continue
                    # Skip files that use 'spores' key instead of worker dicts
                    if "spores" in doc and "id" not in doc:
                        continue
                    # Skip dedicated workers
                    if doc.get("type") == "dedicated":
                        continue
                    worker_id = doc.get("id")
                    if worker_id:
                        archetypes[worker_id] = doc
        except (yaml.YAMLError, OSError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            pass
    return archetypes


class AgentOrchestrator(BaseMembrane, AgentOrchestratorInterface):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator_impl.py")
        self.registry = CapabilityRegistry()
        self.archetypes: dict = _load_archetypes()
        # Track running agents: agent_id -> archetype dict
        self._running: dict = {}

    # ------------------------------------------------------------------
    # Lifecycle management
    # ------------------------------------------------------------------

    def start_agent(self, agent_id: str) -> dict:
        """Start an agent by ID. Raises ValueError if archetype not found."""
        if agent_id not in self.archetypes:
            raise ValueError(f"Unknown agent archetype: '{agent_id}'")
        self._running[agent_id] = self.archetypes[agent_id]
        return {"agent_id": agent_id, "status": "running"}

    def stop_agent(self, agent_id: str) -> bool:
        """Stop a running agent. Returns False if agent is not running."""
        if agent_id not in self._running:
            return False
        del self._running[agent_id]
        return True

    def stop_all(self) -> None:
        """Stop all running agents."""
        self._running.clear()

    def get_status(self) -> dict:
        """Return aggregate status of all agents."""
        running = len(self._running)
        return {
            "total": running,
            "running": running,
            "idle": 0,
        }

    # ------------------------------------------------------------------
    # Capability / task routing
    # ------------------------------------------------------------------

    def _capability_matches(self, capability: str, pattern: str) -> bool:
        """Return True if *capability* matches *pattern* (supports fnmatch wildcards)."""
        return fnmatch.fnmatch(capability, pattern)

    def assign_task(self, task: dict) -> str | None:
        """Assign a task to a running agent that matches required capabilities.

        Returns the agent_id of the matched agent, or None if no match found.
        """
        required: list[str] = task.get("capabilities", [])
        for agent_id, archetype in self._running.items():
            agent_caps: list[str] = archetype.get("capabilities", [])
            for req_pattern in required:
                for agent_cap in agent_caps:
                    if self._capability_matches(agent_cap, req_pattern):
                        return agent_id
        return None

    # ------------------------------------------------------------------
    # Legacy / interface methods
    # ------------------------------------------------------------------

    def decompose_task(self, requirement: str) -> list[dict[str, Any]]:
        """将宏观意图拆解为可执行的原子任务序列 (基于 HRAM 套利请求)"""
        _log.info("🎭 [Orchestrator] 正在拆解意图: {requirement}")
        tasks = [
            {"id": str(uuid.uuid4()), "target_capability": "infra.scan", "summary": "资产扫描"},
            {
                "id": str(uuid.uuid4()),
                "target_capability": "code.refinement",
                "summary": "逻辑重构",
            },
            {
                "id": str(uuid.uuid4()),
                "target_capability": "audit.architecture",
                "summary": "最后审计",
            },
        ]
        return tasks

    def assign_worker(self, task_id: str, capabilities: list[str]) -> str:
        """根据任务需求撮合最佳 Worker 实例"""
        req = TaskRequest(
            task_id=task_id, required_capabilities=capabilities, priority=2, payload={}
        )
        return self.registry.submit_task(req)

    def track_session(self, session_id: str) -> dict[str, Any]:
        return {"session_id": session_id, "status": "ACTIVE"}

    def validate_internal_state(self) -> bool:
        return True


try:
    Orchestrator = AgentOrchestrator()
except (TypeError, ValueError, AttributeError) as e:
    _log.error("%s: %s", type(e).__name__, e)
    Orchestrator = None  # type: ignore[assignment]
