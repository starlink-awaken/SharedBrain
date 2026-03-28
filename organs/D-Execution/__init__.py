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

from __future__ import annotations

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

# ─── Symphony Protocol ───────────────────────────────────────────────────────
from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner

# ─── Result Bus ──────────────────────────────────────────────────────────────
from organs.D_Execution.organs.engine.result_bus import ResultBus

# ─── Worker Abstraction ──────────────────────────────────────────────────────
from organs.D_Execution.organs.worker_abstraction import (
    WorkerAbstract,
    WorkerCapability,
    WorkerMetrics,
    WorkerStatus,
    WorkerType,
)

# ─── Synapse / CLI Driver ────────────────────────────────────────────────────
from organs.D_Execution.organs.base_synapse import (
    SynapseDriver,
    SynapseResult,
)

# ─── Tool & Skill System ─────────────────────────────────────────────────────
from organs.D_Execution.organs.tool_registry import (
    ParameterSchema,
    ToolCall,
    ToolRegistry,
    ToolResult,
    ToolSchema,
    get_default_registry,
)
from organs.D_Execution.organs.skill_extractor import SkillExtractor
from organs.D_Execution.organs.intent_classifier import ComplexityLevel

# ─── Intent Classification ────────────────────────────────────────────────────
from organs.D_Execution.organs.intent_classifier import (
    ClassificationResult,
    IntentClassifier,
)

# ─── Task Management ─────────────────────────────────────────────────────────
from organs.D_Execution.organs.task_context import (
    TaskConstraints,
    TaskPriority,
    TaskStatus,
    TaskType,
    create_symphony_task,
)
from organs.D_Execution.organs.task_decomposer import TaskDecomposer

# ─── Universal Worker ─────────────────────────────────────────────────────────
from organs.D_Execution.organs.universal_worker import (
    UniversalWorker,
    WorkerManager,
)

# ─── Worker Profiles ─────────────────────────────────────────────────────────
from organs.D_Execution.organs.worker_profile import (
    BaseWorkerProfile,
    ClaudeWorkerProfile,
    GenericWorkerProfile,
    GeminiWorkerProfile,
    KiroWorkerProfile,
    OpenCodeWorkerProfile,
    get_worker_profile,
)

# ─── LLM Provider Registry ───────────────────────────────────────────────────
from organs.D_Execution.llm_registry import (
    LLMProviderRegistry,
    get_registry,
)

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

# ─── Orchestrator ────────────────────────────────────────────────────────────
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

# ─── Communication ────────────────────────────────────────────────────────────
from organs.D_Execution.organs.communication.message_broker import MessageBroker

# ─── Interfaces / Adapters ──────────────────────────────────────────────────
from organs.D_Execution.interfaces.cli_adapter import ICliAdapter as IClientAdapter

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
