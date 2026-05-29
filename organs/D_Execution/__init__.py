from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
D-Execution — 任务执行器官 (Task Execution Organ)

Public interface for the D-Execution organ. All top-level imports should
be done from this module, not from submodules directly.

Key exports:
- IntentParticle / VisionParticle / MetabolicStage — 意图粒子模型
- SymphonyProtocolRunner            — 交响乐协议执行器
- ResultBus                         — 进程内结果路由总线
- WorkerAbstract / WorkerType / ... — Worker 抽象层
- SynapseDriver / SynapseResult     — 突触驱动基类
- ArterialOrchestrator              — 主 Orchestrator
- ToolRegistry / SkillExtractor     — 工具与技能系统
- UniversalWorker                   — 通用 Worker 实现
- MessageBroker                     — 消息代理
"""


# ─── Interfaces / Adapters ──────────────────────────────────────────────────
from organs.D_Execution.interfaces.cli_adapter import ICliAdapter as IClientAdapter

# ─── LLM Provider Registry ───────────────────────────────────────────────────
try:
    from organs.D_Execution.llm_registry import (
        LLMProviderRegistry,
        get_registry,
    )
except ImportError:  # optional runtime dependency (e.g. httpx) may be absent in unit env
    LLMProviderRegistry = None

    def get_registry():
        raise ImportError(
            "organs.D_Execution.llm_registry is unavailable because optional "
            "dependencies are not installed"
        )

# ─── Orchestrator ────────────────────────────────────────────────────────────
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

# ─── Synapse / CLI Driver ────────────────────────────────────────────────────
from organs.D_Execution.organs.base_synapse import (
    SynapseDriver,
    SynapseResult,
)

# ─── Communication ────────────────────────────────────────────────────────────
from organs.D_Execution.organs.communication.message_broker import MessageBroker

# ─── Result Bus ──────────────────────────────────────────────────────────────
from organs.D_Execution.organs.engine.result_bus import ResultBus

# ─── ILS / Governance Types ─────────────────────────────────────────────────
from organs.D_Execution.organs.ils_types import (
    ActionIntent,
    AuthorizationError,
    AuthorizationResult,
    DecisionEnum,
    Event,
    EventType,
    GovernanceDecision,
    RiskAssessment,
    RiskLevel,
    ValidationError,
    ValidationResult,
)

# ─── Intent Classification ────────────────────────────────────────────────────
try:
    from organs.D_Execution.organs.intent_classifier import (
        ClassificationResult,
        ComplexityLevel,
        IntentClassifier,
    )
except ImportError:  # optional intelligence dependency chain may be absent in unit env
    ClassificationResult = None
    ComplexityLevel = None

    class IntentClassifier:  # type: ignore[no-redef]
        def __init__(self, *_args, **_kwargs) -> None:
            raise ImportError(
                "organs.D_Execution.organs.intent_classifier is unavailable because optional "
                "intelligence dependencies are not installed"
            )

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {Intent, Execution, Result, Protocol, Worker, Synapse}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Init)}
# 功能 ⊢ {Execute, Orchestrate, Route, Abstract, Drive}
# =============================================================================
# ─── Intent Particle (core domain model) ────────────────────────────────────
from organs.D_Execution.organs.intent_particle import (
    IntentParticle,
    MetabolicStage,
    VisionParticle,
)
from organs.D_Execution.organs.skill_extractor import SkillExtractor

# ─── Symphony Protocol ───────────────────────────────────────────────────────
from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner

# ─── Task Management ─────────────────────────────────────────────────────────
from organs.D_Execution.organs.task_context import (
    TaskConstraints,
    TaskPriority,
    TaskStatus,
    TaskType,
    create_symphony_task,
)
from organs.D_Execution.organs.task_decomposer import TaskDecomposer

# ─── Tool & Skill System ─────────────────────────────────────────────────────
from organs.D_Execution.organs.tool_registry import (
    ParameterSchema,
    ToolCall,
    ToolRegistry,
    ToolResult,
    ToolSchema,
    get_default_registry,
)

# ─── Universal Worker ─────────────────────────────────────────────────────────
try:
    from organs.D_Execution.organs.universal_worker import (
        UniversalWorker,
        WorkerManager,
    )
except ImportError:  # optional dependency (e.g. yaml) may be absent in unit env
    UniversalWorker = None
    WorkerManager = None

# ─── Worker Abstraction ──────────────────────────────────────────────────────
from organs.D_Execution.organs.worker_abstraction import (
    WorkerAbstract,
    WorkerCapability,
    WorkerMetrics,
    WorkerStatus,
    WorkerType,
)

# ─── Worker Profiles ─────────────────────────────────────────────────────────
try:
    from organs.D_Execution.organs.worker_profile import (
        BaseWorkerProfile,
        ClaudeWorkerProfile,
        GeminiWorkerProfile,
        GenericWorkerProfile,
        KiroWorkerProfile,
        OpenCodeWorkerProfile,
        get_worker_profile,
    )
except ImportError:  # optional dependency (e.g. pydantic) may be absent in unit env
    BaseWorkerProfile = None
    ClaudeWorkerProfile = None
    GeminiWorkerProfile = None
    GenericWorkerProfile = None
    KiroWorkerProfile = None
    OpenCodeWorkerProfile = None

    def get_worker_profile(*_args, **_kwargs):
        raise ImportError(
            "organs.D_Execution.organs.worker_profile is unavailable because optional "
            "dependencies are not installed"
        )

__all__: list[str] = [
    # Intent Particle (core domain model)
    "IntentParticle",
    "VisionParticle",
    "MetabolicStage",
    # Symphony Protocol
    "SymphonyProtocolRunner",
    # Result Bus
    "ResultBus",
    # Worker Abstraction
    "WorkerAbstract",
    "WorkerType",
    "WorkerStatus",
    "WorkerCapability",
    "WorkerMetrics",
    # Synapse
    "SynapseDriver",
    "SynapseResult",
    # Tool & Skill
    "ToolRegistry",
    "ToolSchema",
    "ToolCall",
    "ToolResult",
    "ParameterSchema",
    "get_default_registry",
    "SkillExtractor",
    "ComplexityLevel",
    # Intent Classification
    "IntentClassifier",
    "ClassificationResult",
    # Task Management
    "TaskDecomposer",
    "TaskConstraints",
    "TaskPriority",
    "TaskStatus",
    "TaskType",
    "create_symphony_task",
    # Universal Worker
    "UniversalWorker",
    "WorkerManager",
    # Worker Profiles
    "BaseWorkerProfile",
    "ClaudeWorkerProfile",
    "GeminiWorkerProfile",
    "KiroWorkerProfile",
    "OpenCodeWorkerProfile",
    "GenericWorkerProfile",
    "get_worker_profile",
    # LLM Provider
    "LLMProviderRegistry",
    "get_registry",
    # ILS / Governance Types
    "DecisionEnum",
    "RiskLevel",
    "EventType",
    "ActionIntent",
    "AuthorizationResult",
    "GovernanceDecision",
    "ValidationResult",
    "RiskAssessment",
    "Event",
    "ValidationError",
    "AuthorizationError",
    # Orchestrator
    "ArterialOrchestrator",
    # Communication
    "MessageBroker",
    # Interfaces / Adapters
    "IClientAdapter",
]
