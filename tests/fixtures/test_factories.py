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
# Test Factories ≡ Test
# 内涵 ≝ {Test, Factories}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFactories)}
# 功能 ⊢ {Test_Factories, Init_Test, Validate_Factories}
# =============================================================================

"""
测试数据工厂单元测试

验证工厂生成的数据正确性、可重现性和多样性
"""

from tests.fixtures import (
    AgentCardFactory,
    EconomyFactory,
    Factory,
    HighLoadFactory,
    ImmunityFactory,
    IntentParticleFactory,
    LargeScaleFactory,
    LifecycleScenarioFactory,
    MemoryFactory,
    TaskRequestFactory,
)

# ════════════════════════════════════════════════════════════════
# 工厂基类测试
# ════════════════════════════════════════════════════════════════


class TestFactoryBase:
    """工厂基类测试"""

    def test_fake_uuid_format(self):
        """UUID 格式正确"""
        uuid = Factory.fake_uuid()
        assert len(uuid) == 8
        assert all(c in "0123456789abcdef" for c in uuid)

    def test_fake_timestamp(self):
        """时间戳正确"""
        ts = Factory.fake_timestamp()
        assert isinstance(ts, float)
        assert ts > 0

    def test_fake_choice(self):
        """随机选择"""
        choices = [1, 2, 3, 4, 5]
        result = Factory.fake_choice(choices)
        assert result in choices

    def test_fake_choice_reproducible(self):
        """随机选择可重现"""
        Factory.seed(42)
        r1 = Factory.fake_choice([1, 2, 3, 4, 5])

        Factory.seed(42)
        r2 = Factory.fake_choice([1, 2, 3, 4, 5])

        assert r1 == r2
        Factory.reset_seed()

    def test_fake_int_range(self):
        """整数范围正确"""
        result = Factory.fake_int(1, 10)
        assert 1 <= result <= 10

    def test_fake_float_range(self):
        """浮点数范围正确"""
        result = Factory.fake_float(0.0, 1.0)
        assert 0.0 <= result <= 1.0

    def test_fake_string_length(self):
        """字符串长度正确"""
        result = Factory.fake_string(length=20)
        assert len(result) == 20

    def test_fake_string_prefix(self):
        """字符串前缀正确"""
        result = Factory.fake_string(length=10, prefix="TEST_")
        assert result.startswith("TEST_")


# ════════════════════════════════════════════════════════════════
# Agent Card 工厂测试
# ════════════════════════════════════════════════════════════════


class TestAgentCardFactory:
    """Agent Card 工厂测试"""

    def test_create_default(self):
        """默认创建"""
        agent = AgentCardFactory.create()

        assert agent.agent_id.startswith("agent-")
        assert agent.agent_instance_id.startswith("inst-")
        assert agent.persona in AgentCardFactory.PERSONAS
        assert len(agent.capabilities) > 0

    def test_create_with_overrides(self):
        """带覆盖创建"""
        agent = AgentCardFactory.create(
            agent_id="custom-id",
            persona="Custom Persona",
        )

        assert agent.agent_id == "custom-id"
        assert agent.persona == "Custom Persona"

    def test_cli_agent(self):
        """CLI Agent"""
        agent = AgentCardFactory.cli_agent()

        assert "cli.execute" in agent.capabilities
        assert "shell.run" in agent.capabilities

    def test_ide_agent(self):
        """IDE Agent"""
        agent = AgentCardFactory.ide_agent()

        assert "code.edit" in agent.capabilities
        assert "file.navigate" in agent.capabilities

    def test_reviewer_agent(self):
        """Reviewer Agent"""
        agent = AgentCardFactory.reviewer_agent()

        assert "code.review" in agent.capabilities
        assert "quality.check" in agent.capabilities

    def test_multiple_agents_unique(self):
        """多个 Agent ID 唯一"""
        agents = [AgentCardFactory.create() for _ in range(10)]
        ids = [a.agent_id for a in agents]

        assert len(set(ids)) == len(ids)


# ════════════════════════════════════════════════════════════════
# Task Request 工厂测试
# ════════════════════════════════════════════════════════════════


class TestTaskRequestFactory:
    """任务请求工厂测试"""

    def test_create_default(self):
        """默认创建"""
        task = TaskRequestFactory.create()

        assert task.task_id.startswith("task-")
        assert len(task.required_capabilities) > 0
        assert task.priority == 2

    def test_create_with_priority(self):
        """带优先级创建"""
        task = TaskRequestFactory.create(priority=0)

        assert task.priority == 0

    def test_high_priority_task(self):
        """高优先级任务"""
        task = TaskRequestFactory.high_priority_task()

        assert task.priority == 0

    def test_low_priority_task(self):
        """低优先级任务"""
        task = TaskRequestFactory.low_priority_task()

        assert task.priority == 3


# ════════════════════════════════════════════════════════════════
# Intent Particle 工厂测试
# ════════════════════════════════════════════════════════════════


class TestIntentParticleFactory:
    """意图粒子工厂测试"""

    def test_create_default(self):
        """默认创建"""
        particle = IntentParticleFactory.create()

        assert particle.id.startswith("PARTICLE_")
        assert particle.raw_intent in IntentParticleFactory.INTENTS
        assert particle.stage == "ingested"

    def test_create_with_stage(self):
        """带阶段创建"""
        particle = IntentParticleFactory.create(stage="synthesized")

        assert particle.stage == "synthesized"

    def test_synthesized_particle(self):
        """合成粒子"""
        particle = IntentParticleFactory.synthesized_particle()

        assert particle.stage == "synthesized"

    def test_ingested_particle(self):
        """摄入粒子"""
        particle = IntentParticleFactory.ingested_particle()

        assert particle.stage == "ingested"


# ════════════════════════════════════════════════════════════════
# Economy 工厂测试
# ════════════════════════════════════════════════════════════════


class TestEconomyFactory:
    """经济数据工厂测试"""

    def test_create_default(self):
        """默认创建"""
        economy = EconomyFactory.create()

        assert economy.initial_balance == 100000.0
        assert len(economy.transactions) == 0

    def test_create_with_balance(self):
        """带余额创建"""
        economy = EconomyFactory.create(initial_balance=50000.0)

        assert economy.initial_balance == 50000.0

    def test_low_balance(self):
        """低余额"""
        economy = EconomyFactory.low_balance()

        assert economy.initial_balance == 5000.0

    def test_high_balance(self):
        """高余额"""
        economy = EconomyFactory.high_balance()

        assert economy.initial_balance == 1000000.0

    def test_with_transactions(self):
        """带交易记录"""
        economy = EconomyFactory.with_transactions(count=10)

        assert len(economy.transactions) == 10
        assert all("type" in tx for tx in economy.transactions)


# ════════════════════════════════════════════════════════════════
# Memory 工厂测试
# ════════════════════════════════════════════════════════════════


class TestMemoryFactory:
    """记忆数据工厂测试"""

    def test_create_default(self):
        """默认创建"""
        memory = MemoryFactory.create()

        assert memory.agent_id.startswith("agent-")
        assert memory.task_id.startswith("task-")
        assert memory.layer in MemoryFactory.LAYERS

    def test_transient_memory(self):
        """临时记忆"""
        memory = MemoryFactory.transient_memory({"key": "value"})

        assert memory.layer == "transient"
        assert memory.entries == {"key": "value"}

    def test_private_memory(self):
        """私有记忆"""
        memory = MemoryFactory.private_memory()

        assert memory.layer == "private"

    def test_shared_memory(self):
        """共享记忆"""
        memory = MemoryFactory.shared_memory()

        assert memory.layer == "shared"


# ════════════════════════════════════════════════════════════════
# Immunity 工厂测试
# ════════════════════════════════════════════════════════════════


class TestImmunityFactory:
    """免疫数据工厂测试"""

    def test_create_default(self):
        """默认创建"""
        immunity = ImmunityFactory.create()

        assert immunity.agent_id.startswith("agent-")
        assert immunity.violation_score == 0

    def test_clean_agent(self):
        """干净 Agent"""
        immunity = ImmunityFactory.clean_agent()

        assert immunity.violation_score == 0
        assert len(immunity.threats) == 0

    def test_suspicious_agent(self):
        """可疑 Agent"""
        immunity = ImmunityFactory.suspicious_agent(threat_count=5)

        assert len(immunity.threats) == 5
        assert immunity.violation_score > 0

        # 验证评分计算 (sum of level^2)
        expected_score = sum(t["level"] ** 2 for t in immunity.threats)
        assert immunity.violation_score == expected_score


# ════════════════════════════════════════════════════════════════
# Lifecycle Scenario 工厂测试
# ════════════════════════════════════════════════════════════════


class TestLifecycleScenarioFactory:
    """生命周期场景工厂测试"""

    def test_create_simple(self):
        """创建简单场景"""
        scenario = LifecycleScenarioFactory.simple_scenario()

        assert scenario.name == "simple_task"
        assert len(scenario.agents) == 1

    def test_create_multi_agent(self):
        """创建多 Agent 场景"""
        scenario = LifecycleScenarioFactory.multi_agent_scenario()

        assert scenario.name == "multi_agent"
        assert len(scenario.agents) == 3

    def test_create_emergency(self):
        """创建紧急场景"""
        scenario = LifecycleScenarioFactory.emergency_scenario()

        assert scenario.name == "emergency_response"
        assert len(scenario.agents) == 2


# ════════════════════════════════════════════════════════════════
# 压力测试工厂测试
# ════════════════════════════════════════════════════════════════


class TestHighLoadFactory:
    """高负载工厂测试"""

    def test_many_agents(self):
        """生成大量 Agent"""
        agents = HighLoadFactory.many_agents(count=50)

        assert len(agents) == 50
        assert all(isinstance(a.agent_id, str) for a in agents)

    def test_many_tasks(self):
        """生成大量任务"""
        tasks = HighLoadFactory.many_tasks(count=100)

        assert len(tasks) == 100
        assert all(isinstance(t.task_id, str) for t in tasks)

    def test_many_transactions(self):
        """生成大量交易"""
        economy = HighLoadFactory.many_transactions(count=500)

        assert len(economy.transactions) == 500


class TestLargeScaleFactory:
    """大规模工厂测试"""

    def test_full_system_state(self):
        """生成完整系统状态"""
        state = LargeScaleFactory.full_system_state()

        assert "agents" in state
        assert "tasks" in state
        assert "economy" in state
        assert "memories" in state
        assert "immunity_records" in state

        assert len(state["agents"]) == 50
        assert len(state["tasks"]) == 500
        assert len(state["memories"]) == 100


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestFactoryIntegration:
    """工厂集成测试"""

    def test_seed_affects_random_factories(self):
        """种子影响随机工厂"""
        Factory.seed(123)
        agent1 = AgentCardFactory.create()

        Factory.seed(123)
        agent2 = AgentCardFactory.create()

        # persona 是随机选择的，应该相同
        assert agent1.persona == agent2.persona
        Factory.reset_seed()

    def test_compose_factories(self):
        """组合工厂"""
        agent = AgentCardFactory.create()
        task = TaskRequestFactory.create(required_capabilities=agent.capabilities[:1])

        assert task.required_capabilities[0] in agent.capabilities

    def test_scenario_uses_factories(self):
        """场景使用工厂"""
        scenario = LifecycleScenarioFactory.multi_agent_scenario()

        # 验证场景中的 Agent 是通过工厂生成的
        assert len(scenario.agents) == 3
        assert all(hasattr(a, "persona") for a in scenario.agents)
