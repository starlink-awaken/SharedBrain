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
import sys
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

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
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L3
Constraint: "[!!] INTENT_PARTICLE_STRICT_DEFINITION"
Summary: '意图粒子 (IntentParticle) 核心定义：SharedBrain 代谢系统的最小智力单位。'
---
"""

_log = logging.getLogger(__name__)

# Keep canonical and legacy import paths bound to the same module object.
_CURRENT_MODULE = sys.modules[__name__]
sys.modules.setdefault("intent_particle", _CURRENT_MODULE)
sys.modules.setdefault("organs.D_Execution.organs.intent_particle", _CURRENT_MODULE)


class MetabolicStage(Enum):
    """意图代谢的生命周期阶段"""

    INGESTED = "ingested"  # 已摄入：原始意图刚进入系统
    PLANNING = "planning"  # 规划中：正在进行愿景拆解
    DIGESTING = "digesting"  # 消化中：正在进行语义拆解与 DAG 构建
    ABSORBED = "absorbed"  # 已吸收：任务已撮合至具体的 Role/Worker
    METABOLIZING = "metabolizing"  # 代谢中：Worker 正在物理执行
    SYNTHESIZED = "synthesized"  # 已合成：任务成功完成，产生价值
    EXCRETED = "excreted"  # 已排泄：任务失败、超时或被主动抛弃


@dataclass
class IntentParticle:
    """意图粒子 - 任务的物质化与全息表示"""

    # --- 0. 粒子类型 (支持多态) ---
    particle_type: str = "intent"

    # --- 1. 身份识别 ---
    id: str = field(default_factory=lambda: f"INTENT-{uuid.uuid4().hex[:8].upper()}")
    parent_id: str | None = None
    root_id: str | None = None

    # --- 2. 意图核心 ---
    intent: str = ""
    intent_hash: str = field(default="")  # 用于语义去重

    # --- 3. 生命周期状态 ---
    stage: MetabolicStage = MetabolicStage.INGESTED
    birth_time: float = field(default_factory=time.time)
    assignment_time: float | None = None
    completion_time: float | None = None

    # --- 3.1 韧性与容错 (Resilience) ---
    retry_count: int = 0
    max_retries: int = 3
    failure_reason: str | None = None

    # --- 4. 能量与价值 (实事求是准则) ---
    estimated_eu: float = 1.0  # 预估能量单位消耗
    actual_eu: float = 0.0  # 实际产生的消耗
    expected_nectar: float = 1.2  # 预期产生的价值回报

    # --- 5. 能力与协同契约 ---
    required_capabilities: list[str] = field(default_factory=list)
    symphony_phase: int = 3  # 默认为 Phase 3 (Implementation)
    priority: int = 5  # 1-10

    # --- 6. 依赖拓扑 (DAG) ---
    dependencies: list[str] = field(default_factory=list)  # 依赖的粒子 ID 列表

    # --- 7. 物理接驳 ---
    assigned_role: str | None = None
    assigned_worker: str | None = None
    context_snapshot: dict[str, Any] = field(default_factory=dict)

    # --- 8. 代谢产物 ---
    payload: dict[str, Any] = field(default_factory=dict)
    output: Any | None = None
    error_log: str | None = None
    usage: dict[str, Any] | None = None  # [Evolution V2] 真实资源消耗记录

    def __post_init__(self) -> None:
        if not self.root_id:
            self.root_id = self.id

    def to_dict(self) -> dict[str, Any]:
        """将粒子状态转换为可序列化的字典。

        Returns:
            包含粒子所有属性的字典，枚举值转换为字符串。
        """
        data = dict(self.__dict__.items())
        data["stage"] = self.stage.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> IntentParticle:
        """从字典还原粒子 (支持多态还原)。

        Args:
            data: 包含粒子属性的字典。

        Returns:
            还原后的 IntentParticle 或其子类实例。
        """
        # 处理枚举
        if "stage" in data and isinstance(data["stage"], str):
            data["stage"] = MetabolicStage(data["stage"])

        # 多态实例化
        p_type = data.get("particle_type", "intent")
        if p_type == "vision":
            return VisionParticle(**data)

        return cls(**data)

    def is_ready(self, completed_ids: list[str]) -> bool:
        """检查依赖是否已满足。

        Args:
            completed_ids: 已完成的粒子 ID 列表。

        Returns:
            如果所有依赖都已完成，则返回 True。
        """
        return all(dep in completed_ids for dep in self.dependencies)


@dataclass
class VisionParticle(IntentParticle):
    """愿景粒子 - 顶层战略意图的物质化，负责代谢与分形拆解为子意图粒子。"""

    # 强制覆盖基础类型
    particle_type: str = "vision"

    # --- 愿景专属特征 ---
    vision_domain: str = "general"
    strategic_goals: list[str] = field(default_factory=list)
    success_criteria: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not self.id.startswith("VISION-"):
            # 覆写默认生成的 INTENT- 前缀
            self.id = self.id.replace("INTENT-", "VISION-")
        if getattr(self, "root_id", "").startswith("INTENT-"):
            self.root_id = self.id
