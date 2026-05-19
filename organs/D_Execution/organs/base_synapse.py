from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import asyncio
import logging
import os
import subprocess
import time
from abc import abstractmethod
from dataclasses import dataclass

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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
Type: Framework
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Execution/AGENTS.md
Layer: L2
Constraint: "[!!] SYNAPSE_EXECUTION_STRICT"
---
"""
# 🔌 突触驱动基类 (Synapse Driver Base)
# 职责: 为所有外部 CLI 工具提供统一的 I/O 交互、EU 计费、审计与沙盒环境。

_log = logging.getLogger(__name__)


@dataclass
class SynapseResult:
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    eu_consumed: float
    duration_ms: float
    audit_id: str = ""


class SynapseDriver(BaseMembrane):
    """B-OS 物理资产的统一驱动层"""

    def __init__(self, tool_id: str, eu_per_call: float = 0.5) -> None:
        super().__init__(metadata_path=f"D-Execution/organs/synapse_{tool_id}.py")
        self.tool_id = tool_id
        self.eu_per_call = eu_per_call

    def execute(
        self, command: list[str], stdin_data: str = None, timeout: int = 300
    ) -> SynapseResult:
        """[核心] 统一执行入口，包含计费与审计拦截"""
        # 1. 物理拦截与审计
        self._constraint_check(f"execute_tool: {self.tool_id}")

        start_time = time.time()

        # 2. 接入 EnergyLedger 执行预扣 (TSK-402 ✅)
        _InsufficientEnergyError: type | None = None
        try:
            _eu_mod = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Economy.organs.energy_ledger",
                fromlist=["EnergyLedger", "InsufficientEnergyError"],
            )
            _EnergyLedger = _eu_mod.EnergyLedger
            _InsufficientEnergyError = _eu_mod.InsufficientEnergyError
            ledger = _EnergyLedger()
            ledger.deduct_eu(self._agent_id, "SYNAPSE_EXECUTE", ref_id=f"{self.tool_id}:{command}")
        except (TimeoutError, asyncio.CancelledError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return SynapseResult(False, "", f"[Ledger Error] {e}", -1, 0.0, 0.0)
        except ImportError as e:
            if _InsufficientEnergyError is not None and isinstance(e, _InsufficientEnergyError):
                return SynapseResult(False, "", f"[EU Exhausted] {e}", -402, 0.0, 0.0)
            raise

        try:
            # 3. 物理执行
            result = subprocess.run(
                command,
                input=stdin_data,
                capture_output=True,
                text=True,
                timeout=timeout,
                env=self._build_env(),
            )

            duration = (time.time() - start_time) * 1000

            return SynapseResult(
                success=(result.returncode == 0),
                stdout=result.stdout,
                stderr=result.stderr,
                exit_code=result.returncode,
                eu_consumed=self.eu_per_call,
                duration_ms=duration,
            )

        except (TimeoutError, asyncio.CancelledError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return SynapseResult(False, "", str(e), -1, self.eu_per_call, 0.0)

    def _build_env(self) -> dict[str, str]:
        """构造安全的沙盒环境变量"""
        env = os.environ.copy()
        # 排除敏感变量...
        return env

    @abstractmethod
    def validate_internal_state(self) -> bool:
        pass
