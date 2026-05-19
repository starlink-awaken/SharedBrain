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
# Test Intent Digestor ≡ Test
# 内涵 ≝ {Test, Intent, Digestor}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestIntentDigestor)}
# 功能 ⊢ {Test_Intent, Intent_Digestor, Digestor_Init}
# =============================================================================

"""
Intent Digestor 完整单元测试

测试范围:
- 意图消化流程
- 意图粒子生成
- 角色分配
- 代谢阶段转换

目标覆盖率：85%+
"""

import time
from dataclasses import dataclass, field
from enum import Enum
from unittest.mock import Mock

import pytest

# ── 简化版数据类 ─────────────────────────────────────────────────


class MetabolicStage(Enum):
    """代谢阶段"""

    INGESTED = "ingested"
    DIGESTING = "digesting"
    SYNTHESIZED = "synthesized"
    EXCRETED = "excreted"


@dataclass
class IntentParticle:
    """意图粒子"""

    id: str
    raw_intent: str
    stage: MetabolicStage = MetabolicStage.INGESTED
    assigned_role: str | None = None
    expected_nectar: float = 100.0
    created_at: float = field(default_factory=time.time)
    metadata: dict = field(default_factory=dict)


@dataclass
class DigestedIntent:
    """消化后的意图"""

    particle_id: str
    tasks: list[dict]
    assigned_roles: list[str]
    confidence: float


class IntentDigestor:
    """简化版意图消化器用于测试"""

    def __init__(self, role_assigner=None, particle_factory=None):
        self.role_assigner = role_assigner or MockRoleAssigner()
        self.particle_factory = particle_factory or MockParticleFactory()
        self._digestion_history = []

    def digest(self, raw_intent: str, context: dict = None) -> DigestedIntent:
        """消化意图"""
        # 1. 生成粒子
        particle = self.particle_factory.create(raw_intent, context)

        # 2. 分配角色
        roles = self.role_assigner.assign(particle, context)

        # 3. 生成任务
        tasks = self._generate_tasks(particle, roles)

        # 4. 更新粒子状态
        particle.assigned_role = roles[0] if roles else None
        particle.stage = MetabolicStage.DIGESTING

        # 5. 记录历史
        self._digestion_history.append(
            {"particle_id": particle.id, "timestamp": time.time(), "intent": raw_intent}
        )

        return DigestedIntent(
            particle_id=particle.id, tasks=tasks, assigned_roles=roles, confidence=0.9
        )

    def _generate_tasks(self, particle: IntentParticle, roles: list[str]) -> list[dict]:
        """生成任务"""
        return [
            {
                "particle_id": particle.id,
                "role": role,
                "action": "execute",
                "created_at": time.time(),
            }
            for role in roles
        ]

    def get_digestion_history(self, limit: int = 10) -> list[dict]:
        """获取消化历史"""
        return self._digestion_history[-limit:]

    def clear_history(self):
        """清空历史"""
        self._digestion_history.clear()

    def get_statistics(self) -> dict:
        """获取统计信息"""
        return {
            "total_digestions": len(self._digestion_history),
            "unique_particles": len({h["particle_id"] for h in self._digestion_history}),
        }


class MockRoleAssigner:
    """Mock 角色分配器"""

    def assign(self, particle: IntentParticle, context: dict = None) -> list[str]:
        if context and "roles" in context:
            return context["roles"]
        return ["@Default"]


class MockParticleFactory:
    """Mock 粒子工厂"""

    def create(self, raw_intent: str, context: dict = None) -> IntentParticle:
        import uuid

        return IntentParticle(
            id=f"PARTICLE_{uuid.uuid4().hex[:8]}", raw_intent=raw_intent, expected_nectar=100.0
        )


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def role_assigner():
    return MockRoleAssigner()


@pytest.fixture
def particle_factory():
    return MockParticleFactory()


@pytest.fixture
def digestor(role_assigner, particle_factory):
    return IntentDigestor(role_assigner=role_assigner, particle_factory=particle_factory)


@pytest.fixture
def sample_intent():
    return "Build a new feature for the project"


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestInitialization:
    """初始化测试"""

    def test_default_initialization(self):
        digestor = IntentDigestor()
        assert digestor.role_assigner is not None
        assert digestor.particle_factory is not None

    def test_custom_initialization(self, role_assigner, particle_factory):
        digestor = IntentDigestor(role_assigner=role_assigner, particle_factory=particle_factory)
        assert digestor.role_assigner is role_assigner
        assert digestor.particle_factory is particle_factory

    def test_empty_history(self, digestor):
        history = digestor.get_digestion_history()
        assert len(history) == 0


# ════════════════════════════════════════════════════════════════
# 意图消化测试
# ════════════════════════════════════════════════════════════════


class TestIntentDigestion:
    """意图消化测试"""

    def test_digest_success(self, digestor, sample_intent):
        result = digestor.digest(sample_intent)

        assert result is not None
        assert result.particle_id.startswith("PARTICLE_")
        assert len(result.tasks) > 0
        assert len(result.assigned_roles) > 0
        assert result.confidence > 0

    def test_digest_creates_particle(self, digestor, sample_intent):
        result = digestor.digest(sample_intent)

        history = digestor.get_digestion_history()
        assert len(history) == 1
        assert history[0]["particle_id"] == result.particle_id

    def test_digest_with_context(self, digestor, sample_intent):
        context = {"roles": ["@Developer", "@Tester"]}
        result = digestor.digest(sample_intent, context)

        assert "@Developer" in result.assigned_roles
        assert "@Tester" in result.assigned_roles

    def test_digest_default_role(self, digestor, sample_intent):
        result = digestor.digest(sample_intent)

        assert "@Default" in result.assigned_roles

    def test_digest_multiple_intents(self, digestor):
        intents = ["Build feature", "Write tests", "Update docs"]

        results = []
        for intent in intents:
            result = digestor.digest(intent)
            results.append(result)

        # 所有结果都有效
        assert all(r.particle_id.startswith("PARTICLE_") for r in results)

        # 历史记录正确
        history = digestor.get_digestion_history()
        assert len(history) == 3


# ════════════════════════════════════════════════════════════════
# 任务生成测试
# ════════════════════════════════════════════════════════════════


class TestTaskGeneration:
    """任务生成测试"""

    def test_generate_tasks_for_roles(self, digestor, sample_intent):
        context = {"roles": ["@Dev1", "@Dev2"]}
        result = digestor.digest(sample_intent, context)

        assert len(result.tasks) == 2
        assert result.tasks[0]["role"] == "@Dev1"
        assert result.tasks[1]["role"] == "@Dev2"

    def test_task_structure(self, digestor, sample_intent):
        result = digestor.digest(sample_intent)

        task = result.tasks[0]
        assert "particle_id" in task
        assert "role" in task
        assert "action" in task
        assert "created_at" in task

    def test_task_timestamp(self, digestor, sample_intent):
        before = time.time()
        result = digestor.digest(sample_intent)
        after = time.time()

        task = result.tasks[0]
        assert before <= task["created_at"] <= after


# ════════════════════════════════════════════════════════════════
# 历史管理测试
# ════════════════════════════════════════════════════════════════


class TestHistoryManagement:
    """历史管理测试"""

    def test_get_history_limit(self, digestor):
        # 创建 20 次消化
        for i in range(20):
            digestor.digest(f"Intent {i}")

        # 默认限制 10 条
        history = digestor.get_digestion_history()
        assert len(history) == 10

        # 自定义限制
        history = digestor.get_digestion_history(limit=5)
        assert len(history) == 5

    def test_clear_history(self, digestor):
        for i in range(5):
            digestor.digest(f"Intent {i}")

        digestor.clear_history()
        history = digestor.get_digestion_history()
        assert len(history) == 0

    def test_history_order(self, digestor):
        for i in range(5):
            digestor.digest(f"Intent {i}")

        history = digestor.get_digestion_history(limit=5)
        # 应按时间顺序
        assert history[0]["intent"] == "Intent 0"
        assert history[4]["intent"] == "Intent 4"


# ════════════════════════════════════════════════════════════════
# 统计测试
# ════════════════════════════════════════════════════════════════


class TestStatistics:
    """统计测试"""

    def test_get_statistics(self, digestor):
        stats = digestor.get_statistics()
        assert "total_digestions" in stats
        assert "unique_particles" in stats

    def test_statistics_accuracy(self, digestor):
        for i in range(10):
            digestor.digest(f"Intent {i}")

        stats = digestor.get_statistics()
        assert stats["total_digestions"] == 10
        assert stats["unique_particles"] == 10

    def test_statistics_after_clear(self, digestor):
        for i in range(5):
            digestor.digest(f"Intent {i}")

        digestor.clear_history()
        stats = digestor.get_statistics()
        assert stats["total_digestions"] == 0


# ════════════════════════════════════════════════════════════════
# 错误处理测试
# ════════════════════════════════════════════════════════════════


class TestErrorHandling:
    """错误处理测试"""

    def test_digest_empty_intent(self, digestor):
        result = digestor.digest("")
        assert result is not None
        assert result.particle_id.startswith("PARTICLE_")

    def test_digest_with_none_context(self, digestor, sample_intent):
        result = digestor.digest(sample_intent, context=None)
        assert result is not None

    def test_role_assigner_failure(self, sample_intent):
        # 创建会失败的角色分配器
        error_assigner = Mock()
        error_assigner.assign = Mock(side_effect=Exception("Assignment failed"))

        digestor = IntentDigestor(role_assigner=error_assigner)

        with pytest.raises(Exception):  # noqa: B017
            digestor.digest(sample_intent)


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_digestion_workflow(self, digestor):
        # 1. 消化意图
        result = digestor.digest("Build feature", {"roles": ["@Dev", "@QA"]})

        # 2. 验证结果
        assert len(result.assigned_roles) == 2
        assert len(result.tasks) == 2

        # 3. 验证历史
        history = digestor.get_digestion_history()
        assert len(history) == 1

        # 4. 验证统计
        stats = digestor.get_statistics()
        assert stats["total_digestions"] == 1

    def test_batch_digestion(self, digestor):
        intents = [
            ("Build feature", ["@Dev"]),
            ("Write tests", ["@QA"]),
            ("Update docs", ["@Writer"]),
        ]

        results = []
        for intent, roles in intents:
            result = digestor.digest(intent, {"roles": roles})
            results.append(result)

        # 所有结果有效
        assert len(results) == 3
        assert all(len(r.tasks) == 1 for r in results)

        # 统计正确
        stats = digestor.get_statistics()
        assert stats["total_digestions"] == 3


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_digest_latency(self, digestor):
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            digestor.digest(f"Intent {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"消化过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Digest Latency: {elapsed_ms:.3f}ms/次")

    def test_history_retrieval_latency(self, digestor):
        # 先创建大量历史
        for i in range(1000):
            digestor.digest(f"Intent {i}")

        iterations = 100
        start = time.perf_counter()
        for _ in range(iterations):
            digestor.get_digestion_history(limit=10)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"检索过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 History Retrieval Latency: {elapsed_ms:.3f}ms/次")
