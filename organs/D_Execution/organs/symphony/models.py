from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for models.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================


"""
Symphony Protocol 数据模型定义

包含所有核心数据类、枚举和类型定义。
"""

class SymphonyStage(Enum):
    """
    Symphony Protocol 四阶段定义

    每个阶段有明确的:
    - 进入条件 (Entry Condition)
    - 退出条件 (Exit Condition)
    - 不变量 (Invariant)
    - 输出产物 (Output Artifact)
    """

    ANCHORING = auto()  # S1: 上下文强制注入，基准真理锁定
    SCAFFOLDING = auto()  # S2: 架构边界推导，接口契约生成
    IMPLEMENTATION = auto()  # S3: Agent 并行注入，冲突检测
    POLISHING = auto()  # S4: 自博弈审查，测试验证
    COMPLETE = auto()  # S5: 完成


class StageTransition(Enum):
    """阶段转换定义"""

    S1_TO_S2 = "ANCHORING_TO_SCAFFOLDING"
    S2_TO_S3 = "SCAFFOLDING_TO_IMPLEMENTATION"
    S3_TO_S4 = "IMPLEMENTATION_TO_POLISHING"
    S4_TO_COMPLETE = "POLISHING_TO_COMPLETE"


@dataclass
class TransitionCondition:
    """
    阶段转换条件

    Attributes:
        name: 条件名称
        predicate: 条件判断函数
        threshold: 阈值
        description: 条件描述
    """

    name: str
    predicate: Callable[[dict[str, Any]], bool]
    threshold: float = 0.95
    description: str = ""


@dataclass
class StageInvariant:
    """
    阶段不变量

    在阶段执行期间必须始终保持的条件
    """

    name: str
    predicate: Callable[[dict[str, Any]], bool]
    violation_action: str = "ABORT"  # ABORT, WARN, IGNORE


@dataclass
class StageOutput:
    """
    阶段输出产物

    Attributes:
        stage: 阶段名称
        artifacts: 产出物列表
        metadata: 元数据
        quality_metrics: 质量指标
    """

    stage: SymphonyStage
    artifacts: list[dict] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    quality_metrics: dict[str, float] = field(default_factory=dict)


@dataclass
class TransitionResult:
    """
    阶段转换结果

    Attributes:
        success: 是否成功
        from_stage: 源阶段
        to_stage: 目标阶段
        conditions_met: 满足的条件
        conditions_failed: 未满足的条件
        message: 转换消息
        timestamp: 转换时间
    """

    success: bool
    from_stage: SymphonyStage | None
    to_stage: SymphonyStage | None
    conditions_met: list[str] = field(default_factory=list)
    conditions_failed: list[str] = field(default_factory=list)
    message: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class StageHistoryEntry:
    """
    阶段历史记录条目

    Attributes:
        stage: 阶段
        entered_at: 进入时间
        exited_at: 退出时间
        output: 阶段输出
        notes: 备注
    """

    stage: SymphonyStage
    entered_at: datetime
    exited_at: datetime | None = None
    output: StageOutput | None = None
    notes: str = ""


# Agent 能力匹配相关模型


class AgentCapability(Enum):
    """Agent 能力类型"""

    CODE_GENERATION = "code_generation"
    CODE_REVIEW = "code_review"
    TEST_WRITING = "test_writing"
    DOCUMENTATION = "documentation"
    ARCHITECTURE_DESIGN = "architecture_design"
    DEBUGGING = "debugging"
    REFACTORING = "refactoring"
    SECURITY_AUDIT = "security_audit"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"


@dataclass
class AgentProfile:
    """
    Agent 能力画像

    Attributes:
        agent_id: Agent 唯一标识
        capabilities: 能力列表及熟练度 (0-1)
        historical_performance: 历史绩效数据
        current_load: 当前负载 (0-1)
        specialization: 专业领域
    """

    agent_id: str
    capabilities: dict[AgentCapability, float] = field(default_factory=dict)
    historical_performance: dict[str, float] = field(default_factory=dict)
    current_load: float = 0.0
    specialization: str | None = None

    def get_overall_score(self) -> float:
        """获取综合能力评分"""
        if not self.capabilities:
            return 0.0
        return sum(self.capabilities.values()) / len(self.capabilities)


@dataclass
class TaskRequirement:
    """
    任务需求定义

    Attributes:
        task_id: 任务唯一标识
        required_capabilities: 需要的能力
        complexity: 复杂度 (1-10)
        priority: 优先级 (1-10)
        estimated_effort: 预估工时 (小时)
    """

    task_id: str
    required_capabilities: set[AgentCapability]
    complexity: int = 5
    priority: int = 5
    estimated_effort: float = 4.0


# 触发器相关模型


class TriggerType(Enum):
    """触发器类型"""

    CONDITION_MET = "condition_met"  # 条件满足
    TIMEOUT = "timeout"  # 超时触发
    MANUAL = "manual"  # 手动触发
    EXTERNAL_EVENT = "external_event"  # 外部事件


@dataclass
class Trigger:
    """
    触发器定义

    Attributes:
        id: 触发器唯一标识
        name: 触发器名称
        trigger_type: 触发器类型
        condition: 条件判断函数
        action: 触发的动作
        priority: 优先级
        enabled: 是否启用
    """

    id: str
    name: str
    trigger_type: TriggerType
    condition: Callable[[dict[str, Any]], bool]
    action: Callable[[], Any]
    priority: int = 0
    enabled: bool = True


@dataclass
class TriggerResult:
    """
    触发器执行结果

    Attributes:
        trigger_id: 触发器 ID
        triggered: 是否触发
        action_result: 动作执行结果
        message: 执行消息
        timestamp: 执行时间
    """

    trigger_id: str
    triggered: bool
    action_result: Any | None = None
    message: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MatchResult:
    """
    Agent 匹配结果

    Attributes:
        task_id: 任务 ID
        agent_id: 匹配的 Agent ID
        score: 匹配评分
        score_breakdown: 评分明细
    """

    task_id: str
    agent_id: str
    score: float
    score_breakdown: dict[str, float] = field(default_factory=dict)


__all__ = [
    "AgentCapability",
    "AgentProfile",
    "MatchResult",
    "StageHistoryEntry",
    "StageInvariant",
    "StageOutput",
    "StageTransition",
    "SymphonyStage",
    "TaskRequirement",
    "TransitionCondition",
    "TransitionResult",
    "Trigger",
    "TriggerResult",
    "TriggerType",
]
