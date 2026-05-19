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


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
SharedBrain B-OS 测试数据工厂

提供统一的测试数据生成能力，支持：
- 可重现的数据生成
- 领域特定数据
- 场景化数据组合
- 与原型库对齐

使用示例:
    from tests.factories import AgentCardFactory, EconomyFactory

    # 生成 Agent Card
    agent = AgentCardFactory.create()

    # 生成带特定属性的 Agent
    agent = AgentCardFactory.create(agent_id="custom-id", capabilities=["code.review"])

    # 生成经济数据
    ledger = EconomyFactory.create(initial_balance=50000.0)

    # 使用种子确保可重现
    Factory.seed(42)
"""

import random
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path  # noqa: F401
from typing import Any, Dict, List, Optional  # noqa: F401,UP035

# ── 工厂基类 ─────────────────────────────────────────────────


class Factory:
    """工厂基类"""

    _seed: int | None = None

    @classmethod
    def seed(cls, value: int):
        """设置随机种子以确保可重现"""
        cls._seed = value
        random.seed(value)

    @classmethod
    def reset_seed(cls):
        """重置随机种子"""
        cls._seed = None
        random.seed()

    @classmethod
    def fake_uuid(cls) -> str:
        """生成伪随机 UUID"""
        return uuid.uuid4().hex[:8]

    @classmethod
    def fake_timestamp(cls, offset: float = 0) -> float:
        """生成伪随机时间戳"""
        return time.time() + offset

    @classmethod
    def fake_choice(cls, choices: list[Any]) -> Any:
        """从列表中随机选择"""
        return random.choice(choices)

    @classmethod
    def fake_int(cls, min_val: int, max_val: int) -> int:
        """生成随机整数"""
        return random.randint(min_val, max_val)

    @classmethod
    def fake_float(cls, min_val: float, max_val: float) -> float:
        """生成随机浮点数"""
        return random.uniform(min_val, max_val)

    @classmethod
    def fake_string(cls, length: int = 10, prefix: str = "") -> str:
        """生成随机字符串"""
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        return prefix + "".join(random.choice(chars) for _ in range(length))

    @classmethod
    def create(cls, **overrides) -> Any:
        """创建实例 - 子类实现"""
        raise NotImplementedError


# ── 基础数据工厂 ─────────────────────────────────────────────────


@dataclass
class AgentCardData:
    """Agent Card 数据"""

    agent_id: str
    agent_instance_id: str
    persona: str
    capabilities: list[str]
    max_concurrency: int = 1
    priority_affinity: list[int] = field(default_factory=lambda: [0, 1, 2, 3])
    endpoint: str = "local"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskRequestData:
    """任务请求数据"""

    task_id: str
    required_capabilities: list[str]
    preferred_capabilities: list[str] = field(default_factory=list)
    priority: int = 2
    payload: dict[str, Any] = field(default_factory=dict)
    timeout: float = 3600.0


@dataclass
class IntentParticleData:
    """意图粒子数据"""

    id: str
    raw_intent: str
    stage: str = "ingested"
    assigned_role: str | None = None
    expected_nectar: float = 100.0
    created_at: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)


class AgentCardFactory(Factory):
    """Agent Card 工厂"""

    PERSONAS = [
        "Code Reviewer",
        "Test Writer",
        "Documentation Specialist",
        "Architecture Designer",
        "Performance Optimizer",
    ]

    CAPABILITY_SETS = {
        "code": ["code.review", "code.write", "code.refactor"],
        "test": ["test.write", "test.run", "test.debug"],
        "doc": ["doc.write", "doc.review", "doc.generate"],
        "arch": ["arch.design", "arch.review", "arch.validate"],
    }

    @classmethod
    def create(
        cls,
        agent_id: str | None = None,
        agent_instance_id: str | None = None,
        persona: str | None = None,
        capabilities: list[str] | None = None,
        max_concurrency: int = 1,
        **overrides,
    ) -> AgentCardData:
        """创建 Agent Card"""
        return AgentCardData(
            agent_id=agent_id or f"agent-{cls.fake_uuid()}",
            agent_instance_id=agent_instance_id or f"inst-{cls.fake_uuid()}",
            persona=persona or cls.fake_choice(cls.PERSONAS),
            capabilities=capabilities or cls.fake_choice(list(cls.CAPABILITY_SETS.values())),
            max_concurrency=max_concurrency,
            priority_affinity=[0, 1, 2, 3],
            endpoint="local",
            metadata=overrides.get("metadata", {}),
        )

    @classmethod
    def cli_agent(cls) -> AgentCardData:
        """创建 CLI Agent"""
        return cls.create(
            persona="CLI Agent",
            capabilities=["cli.execute", "shell.run"],
        )

    @classmethod
    def ide_agent(cls) -> AgentCardData:
        """创建 IDE Agent"""
        return cls.create(
            persona="IDE Agent",
            capabilities=["code.edit", "file.navigate"],
        )

    @classmethod
    def reviewer_agent(cls) -> AgentCardData:
        """创建 Reviewer Agent"""
        return cls.create(
            persona="Code Reviewer",
            capabilities=["code.review", "quality.check"],
        )


class TaskRequestFactory(Factory):
    """任务请求工厂"""

    CAPABILITIES = [
        "code.review",
        "test.write",
        "doc.generate",
        "arch.design",
        "infra.scan",
    ]

    @classmethod
    def create(
        cls,
        task_id: str | None = None,
        required_capabilities: list[str] | None = None,
        priority: int = 2,
        **overrides,
    ) -> TaskRequestData:
        """创建任务请求"""
        return TaskRequestData(
            task_id=task_id or f"task-{cls.fake_uuid()}",
            required_capabilities=required_capabilities or [cls.fake_choice(cls.CAPABILITIES)],
            preferred_capabilities=overrides.get("preferred_capabilities", []),
            priority=priority,
            payload=overrides.get("payload", {}),
            timeout=overrides.get("timeout", 3600.0),
        )

    @classmethod
    def high_priority_task(cls) -> TaskRequestData:
        """创建高优先级任务"""
        return cls.create(priority=0)

    @classmethod
    def low_priority_task(cls) -> TaskRequestData:
        """创建低优先级任务"""
        return cls.create(priority=3)


class IntentParticleFactory(Factory):
    """意图粒子工厂"""

    STAGES = ["ingested", "digesting", "synthesized", "excreted"]

    INTENTS = [
        "Build a new feature",
        "Fix the bug in module X",
        "Refactor the codebase",
        "Write unit tests",
        "Update documentation",
    ]

    @classmethod
    def create(
        cls,
        particle_id: str | None = None,
        raw_intent: str | None = None,
        stage: str | None = None,
        assigned_role: str | None = None,
        expected_nectar: float = 100.0,
        **overrides,
    ) -> IntentParticleData:
        """创建意图粒子"""
        return IntentParticleData(
            id=particle_id or f"PARTICLE_{cls.fake_uuid()}",
            raw_intent=raw_intent or cls.fake_choice(cls.INTENTS),
            stage=stage or "ingested",
            assigned_role=assigned_role,
            expected_nectar=expected_nectar,
            created_at=cls.fake_timestamp(),
            metadata=overrides.get("metadata", {}),
        )

    @classmethod
    def synthesized_particle(cls) -> IntentParticleData:
        """创建已合成的粒子"""
        return cls.create(stage="synthesized")

    @classmethod
    def ingested_particle(cls) -> IntentParticleData:
        """创建已摄入的粒子"""
        return cls.create(stage="ingested")


# ── 领域数据工厂 ─────────────────────────────────────────────────


@dataclass
class EconomyData:
    """经济数据"""

    initial_balance: float
    transactions: list[dict[str, Any]] = field(default_factory=list)
    nectar_earned: float = 0.0
    eu_spent: float = 0.0


@dataclass
class MemoryData:
    """记忆数据"""

    agent_id: str
    task_id: str
    layer: str  # transient, private, shared, consensus
    entries: dict[str, Any] = field(default_factory=dict)


@dataclass
class ImmunityData:
    """免疫数据"""

    agent_id: str
    threats: list[dict[str, Any]] = field(default_factory=list)
    violation_score: int = 0
    quarantine_items: list[str] = field(default_factory=list)


class EconomyFactory(Factory):
    """经济数据工厂"""

    @classmethod
    def create(
        cls,
        initial_balance: float = 100000.0,
        transactions: list[dict[str, Any]] | None = None,
        **overrides,
    ) -> EconomyData:
        """创建经济数据"""
        return EconomyData(
            initial_balance=initial_balance,
            transactions=transactions or [],
            nectar_earned=overrides.get("nectar_earned", 0.0),
            eu_spent=overrides.get("eu_spent", 0.0),
        )

    @classmethod
    def low_balance(cls) -> EconomyData:
        """创建低余额经济数据"""
        return cls.create(initial_balance=5000.0)

    @classmethod
    def high_balance(cls) -> EconomyData:
        """创建高余额经济数据"""
        return cls.create(initial_balance=1000000.0)

    @classmethod
    def with_transactions(cls, count: int = 10) -> EconomyData:
        """创建带交易记录的经济数据"""
        transactions = []
        for i in range(count):
            tx_type = cls.fake_choice(["debit", "credit"])
            transactions.append(
                {
                    "type": tx_type,
                    "agent_id": f"agent-{cls.fake_uuid()}",
                    "amount": cls.fake_float(-100, 100)
                    if tx_type == "debit"
                    else cls.fake_float(10, 500),
                    "timestamp": cls.fake_timestamp(-i * 100),
                }
            )
        return cls.create(transactions=transactions)


class MemoryFactory(Factory):
    """记忆数据工厂"""

    LAYERS = ["transient", "private", "shared", "consensus"]

    @classmethod
    def create(
        cls,
        agent_id: str | None = None,
        task_id: str | None = None,
        layer: str | None = None,
        entries: dict[str, Any] | None = None,
        **overrides,
    ) -> MemoryData:
        """创建记忆数据"""
        return MemoryData(
            agent_id=agent_id or f"agent-{cls.fake_uuid()}",
            task_id=task_id or f"task-{cls.fake_uuid()}",
            layer=layer or cls.fake_choice(cls.LAYERS),
            entries=entries or {},
        )

    @classmethod
    def transient_memory(cls, entries: dict[str, Any] | None = None) -> MemoryData:
        """创建临时记忆"""
        return cls.create(layer="transient", entries=entries or {})

    @classmethod
    def private_memory(cls, entries: dict[str, Any] | None = None) -> MemoryData:
        """创建私有记忆"""
        return cls.create(layer="private", entries=entries or {})

    @classmethod
    def shared_memory(cls, entries: dict[str, Any] | None = None) -> MemoryData:
        """创建共享记忆"""
        return cls.create(layer="shared", entries=entries or {})


class ImmunityFactory(Factory):
    """免疫数据工厂"""

    THREAT_EVENTS = [
        "UNAUTHORIZED_ACCESS",
        "FILE_MODIFICATION",
        "SYSCALL_ESCAPE",
        "PRIVILEGE_ESCALATION",
        "DATA_EXFILTRATION",
    ]

    @classmethod
    def create(
        cls,
        agent_id: str | None = None,
        threats: list[dict[str, Any]] | None = None,
        violation_score: int = 0,
        **overrides,
    ) -> ImmunityData:
        """创建免疫数据"""
        return ImmunityData(
            agent_id=agent_id or f"agent-{cls.fake_uuid()}",
            threats=threats or [],
            violation_score=violation_score,
            quarantine_items=overrides.get("quarantine_items", []),
        )

    @classmethod
    def clean_agent(cls) -> ImmunityData:
        """创建干净 Agent 的免疫数据"""
        return cls.create(violation_score=0)

    @classmethod
    def suspicious_agent(cls, threat_count: int = 3) -> ImmunityData:
        """创建可疑 Agent 的免疫数据"""
        threats = []
        for i in range(threat_count):
            threats.append(
                {
                    "event": cls.fake_choice(cls.THREAT_EVENTS),
                    "level": cls.fake_int(1, 5),
                    "timestamp": cls.fake_timestamp(-i * 100),
                }
            )

        score = sum(t["level"] ** 2 for t in threats)
        return cls.create(threats=threats, violation_score=score)


# ── 场景数据工厂 ─────────────────────────────────────────────────


@dataclass
class LifecycleScenario:
    """生命周期场景数据"""

    name: str
    intent: str
    expected_outcome: str
    agents: list[AgentCardData]
    initial_economy: EconomyData
    expected_memory_layers: list[str]


class LifecycleScenarioFactory(Factory):
    """生命周期场景工厂"""

    SCENARIOS = {
        "simple_task": {
            "intent": "Complete a simple task",
            "agents": 1,
            "complexity": "low",
        },
        "multi_agent": {
            "intent": "Collaborate on complex project",
            "agents": 3,
            "complexity": "high",
        },
        "emergency_response": {
            "intent": "Handle emergency situation",
            "agents": 2,
            "complexity": "critical",
        },
    }

    @classmethod
    def create(cls, scenario_name: str = "simple_task", **overrides) -> LifecycleScenario:
        """创建生命周期场景"""
        config = cls.SCENARIOS.get(scenario_name, cls.SCENARIOS["simple_task"])

        agents = [AgentCardFactory.create() for _ in range(config["agents"])]

        return LifecycleScenario(
            name=scenario_name,
            intent=overrides.get("intent", config["intent"]),
            expected_outcome=overrides.get("expected_outcome", "success"),
            agents=agents,
            initial_economy=EconomyFactory.create(),
            expected_memory_layers=["transient", "private", "episodic"],
        )

    @classmethod
    def simple_scenario(cls) -> LifecycleScenario:
        """创建简单场景"""
        return cls.create("simple_task")

    @classmethod
    def multi_agent_scenario(cls) -> LifecycleScenario:
        """创建多 Agent 场景"""
        return cls.create("multi_agent")

    @classmethod
    def emergency_scenario(cls) -> LifecycleScenario:
        """创建紧急场景"""
        return cls.create("emergency_response")


# ── 压力测试数据工厂 ─────────────────────────────────────────────────


class HighLoadFactory(Factory):
    """高负载测试数据工厂"""

    @classmethod
    def many_agents(cls, count: int = 100) -> list[AgentCardData]:
        """生成大量 Agent"""
        return [AgentCardFactory.create() for _ in range(count)]

    @classmethod
    def many_tasks(cls, count: int = 1000) -> list[TaskRequestData]:
        """生成大量任务"""
        return [TaskRequestFactory.create() for _ in range(count)]

    @classmethod
    def many_transactions(cls, count: int = 10000) -> EconomyData:
        """生成大量交易记录"""
        return EconomyFactory.with_transactions(count)


class LargeScaleFactory(Factory):
    """大规模测试数据工厂"""

    @classmethod
    def full_system_state(cls) -> dict[str, Any]:
        """生成完整系统状态"""
        return {
            "agents": cls.many_agents(50),
            "tasks": cls.many_tasks(500),
            "economy": EconomyFactory.with_transactions(1000),
            "memories": [MemoryFactory.create() for _ in range(100)],
            "immunity_records": [ImmunityFactory.suspicious_agent() for _ in range(10)],
        }

    @classmethod
    def many_agents(cls, count: int = 50) -> list[AgentCardData]:
        return HighLoadFactory.many_agents(count)

    @classmethod
    def many_tasks(cls, count: int = 500) -> list[TaskRequestData]:
        return HighLoadFactory.many_tasks(count)


# ── 导出 ─────────────────────────────────────────────────


__all__ = [
    # 基类
    "Factory",
    # 数据类
    "AgentCardData",
    "TaskRequestData",
    "IntentParticleData",
    "EconomyData",
    "MemoryData",
    "ImmunityData",
    "LifecycleScenario",
    # 基础工厂
    "AgentCardFactory",
    "TaskRequestFactory",
    "IntentParticleFactory",
    # 领域工厂
    "EconomyFactory",
    "MemoryFactory",
    "ImmunityFactory",
    # 场景工厂
    "LifecycleScenarioFactory",
    # 压力测试工厂
    "HighLoadFactory",
    "LargeScaleFactory",
]
