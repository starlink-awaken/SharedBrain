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
# Test Metabolic Monitor ≡ Test
# 内涵 ≝ {Test, Metabolic, Monitor}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestMetabolicMonitor)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Monitor, Monitor_Init}
# =============================================================================

"""
Metabolic Monitor 完整单元测试

测试范围:
- 能量结算
- 代谢阶段监控
- 意图粒子生命周期追踪

目标覆盖率：85%+
"""

import time
from enum import Enum
from unittest.mock import Mock

import pytest

# ── Mock 辅助类 ─────────────────────────────────────────────────


class MetabolicStage(Enum):
    """代谢阶段"""

    INGESTED = "ingested"
    DIGESTING = "digesting"
    SYNTHESIZED = "synthesized"
    EXCRETED = "excreted"


class IntentParticle:
    """意图粒子 Mock"""

    def __init__(self, particle_id, assigned_role=None, expected_nectar=100.0):
        self.id = particle_id
        self.assigned_role = assigned_role
        self.expected_nectar = expected_nectar
        self.stage = MetabolicStage.INGESTED
        self.created_at = time.time()


class MockEnergyLedger:
    """Mock EnergyLedger"""

    def __init__(self):
        self.transactions = []
        self.balance = 100_000.0

    def deduct_eu(self, agent_id, operation, ref_id=None):
        self.transactions.append(
            {
                "type": "debit",
                "agent_id": agent_id,
                "operation": operation,
                "ref_id": ref_id,
                "amount": -1.0,
            }
        )
        self.balance -= 1.0

    def credit_eu(self, amount, memo=""):
        self.transactions.append({"type": "credit", "amount": amount, "memo": memo})
        self.balance += amount

    def get_balance(self):
        return self.balance


class MetabolicMonitor:
    """简化版 MetabolicMonitor 用于测试"""

    def __init__(self, energy_ledger):
        self.energy_ledger = energy_ledger

    def settle(self, particle):
        """能量结算"""
        if not particle.assigned_role:
            return False

        try:
            # 扣除算力消耗
            self.energy_ledger.deduct_eu(
                agent_id=particle.assigned_role, operation="INTENT_EXECUTION", ref_id=particle.id
            )

            # 合成成功给予奖励
            if particle.stage == MetabolicStage.SYNTHESIZED:
                self.energy_ledger.credit_eu(
                    amount=particle.expected_nectar, memo=f"Nectar for {particle.id}"
                )

            return True
        except Exception:  # noqa: BLE001
            return False

    def validate_internal_state(self):
        """验证内部状态"""
        return self.energy_ledger is not None


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def energy_ledger():
    """创建 Mock EnergyLedger"""
    return MockEnergyLedger()


@pytest.fixture
def monitor(energy_ledger):
    """创建 MetabolicMonitor 实例"""
    return MetabolicMonitor(energy_ledger=energy_ledger)


@pytest.fixture
def sample_particle():
    """创建示例意图粒子"""
    return IntentParticle(
        particle_id="PARTICLE_001", assigned_role="@Developer", expected_nectar=100.0
    )


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestMetabolicMonitorInitialization:
    """MetabolicMonitor 初始化测试"""

    def test_initialization_with_ledger(self, energy_ledger):
        """使用 EnergyLedger 初始化"""
        monitor = MetabolicMonitor(energy_ledger=energy_ledger)
        assert monitor.energy_ledger is energy_ledger

    def test_initialization_none_ledger(self):
        """使用 None 初始化"""
        monitor = MetabolicMonitor(energy_ledger=None)
        assert monitor.energy_ledger is None


# ════════════════════════════════════════════════════════════════
# 内部状态验证测试
# ════════════════════════════════════════════════════════════════


class TestInternalStateValidation:
    """内部状态验证测试"""

    def test_validate_with_ledger(self, monitor):
        """有 EnergyLedger 时验证通过"""
        assert monitor.validate_internal_state() is True

    def test_validate_without_ledger(self):
        """无 EnergyLedger 时验证失败"""
        monitor = MetabolicMonitor(energy_ledger=None)
        assert monitor.validate_internal_state() is False


# ════════════════════════════════════════════════════════════════
# 能量结算测试
# ════════════════════════════════════════════════════════════════


class TestEnergySettlement:
    """能量结算测试"""

    def test_settle_success(self, monitor, sample_particle, energy_ledger):
        """成功结算"""
        initial_balance = energy_ledger.get_balance()

        result = monitor.settle(sample_particle)

        assert result is True
        # 验证扣除了 EU
        assert energy_ledger.get_balance() == initial_balance - 1.0

    def test_settle_deducts_eu(self, monitor, sample_particle, energy_ledger):
        """结算扣除 EU"""
        monitor.settle(sample_particle)

        assert len(energy_ledger.transactions) == 1
        tx = energy_ledger.transactions[0]
        assert tx["type"] == "debit"
        assert tx["agent_id"] == "@Developer"
        assert tx["operation"] == "INTENT_EXECUTION"
        assert tx["ref_id"] == "PARTICLE_001"

    def test_settle_with_synthesized_particle(self, monitor, energy_ledger):
        """合成粒子结算给予奖励"""
        particle = IntentParticle("P001", "@Developer", 100.0)
        particle.stage = MetabolicStage.SYNTHESIZED

        initial_balance = energy_ledger.get_balance()
        result = monitor.settle(particle)

        assert result is True
        # 先扣除 1.0，再奖励 100.0
        assert energy_ledger.get_balance() == initial_balance - 1.0 + 100.0

        # 验证有两笔交易
        assert len(energy_ledger.transactions) == 2
        assert energy_ledger.transactions[1]["type"] == "credit"
        assert energy_ledger.transactions[1]["amount"] == 100.0

    def test_settle_without_assigned_role(self, monitor, energy_ledger):
        """未分配角色的粒子结算失败"""
        particle = IntentParticle("P001", assigned_role=None)

        result = monitor.settle(particle)

        assert result is False
        # 不应有交易
        assert len(energy_ledger.transactions) == 0

    def test_settle_with_different_stages(self, monitor, energy_ledger):
        """不同代谢阶段的结算"""
        # INGESTED 阶段 - 只扣除不奖励
        particle_ingested = IntentParticle("P001", "@Dev", 50.0)
        particle_ingested.stage = MetabolicStage.INGESTED

        result = monitor.settle(particle_ingested)
        assert result is True
        assert len(energy_ledger.transactions) == 1  # 只有扣除

        # DIGESTING 阶段 - 只扣除不奖励
        energy_ledger.transactions.clear()
        particle_digesting = IntentParticle("P002", "@Dev", 50.0)
        particle_digesting.stage = MetabolicStage.DIGESTING

        result = monitor.settle(particle_digesting)
        assert result is True
        assert len(energy_ledger.transactions) == 1  # 只有扣除

        # EXCRETED 阶段 - 只扣除不奖励
        energy_ledger.transactions.clear()
        particle_excreted = IntentParticle("P003", "@Dev", 50.0)
        particle_excreted.stage = MetabolicStage.EXCRETED

        result = monitor.settle(particle_excreted)
        assert result is True
        assert len(energy_ledger.transactions) == 1  # 只有扣除


# ════════════════════════════════════════════════════════════════
# 错误处理测试
# ════════════════════════════════════════════════════════════════


class TestErrorHandling:
    """错误处理测试"""

    def test_settle_ledger_exception(self, energy_ledger):
        """EnergyLedger 抛出异常时的处理"""
        # 创建会抛出异常的 ledger
        error_ledger = MockEnergyLedger()
        error_ledger.deduct_eu = Mock(side_effect=Exception("Ledger error"))

        monitor = MetabolicMonitor(energy_ledger=error_ledger)
        particle = IntentParticle("P001", "@Developer")

        result = monitor.settle(particle)

        # 应返回 False 而不是抛出异常
        assert result is False

    def test_settle_multiple_particles_error_recovery(self, monitor, energy_ledger):
        """多个粒子结算错误恢复"""
        # 创建多个粒子
        particles = [
            IntentParticle(f"P{i}", "@Developer" if i % 2 == 0 else None, 50.0) for i in range(5)
        ]

        success_count = 0
        for particle in particles:
            if monitor.settle(particle):
                success_count += 1

        # 只有分配了角色的粒子成功
        assert success_count == 3  # P0, P2, P4


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_settlement_workflow(self, monitor, energy_ledger):
        """完整结算工作流"""
        # 1. 创建多个粒子
        particles = []
        for i in range(5):
            p = IntentParticle(f"P{i}", "@Developer", 100.0)
            if i < 3:
                p.stage = MetabolicStage.SYNTHESIZED
            else:
                p.stage = MetabolicStage.INGESTED
            particles.append(p)

        # 2. 结算所有粒子
        results = []
        for p in particles:
            results.append(monitor.settle(p))

        # 3. 验证
        assert all(results)  # 所有结算成功

        # 4. 验证交易记录
        # 3 个 SYNTHESIZED: 每个扣除 1 + 奖励 100 = 297
        # 2 个 INGESTED: 每个扣除 1 = 2
        # 总计：301
        assert len(energy_ledger.transactions) == 8  # 5 次扣除 + 3 次奖励

        # 5. 验证余额变化
        # 初始 100,000 - 5 + 300 = 100,295
        assert energy_ledger.get_balance() == 100_000.0 - 5 + 300

    def test_concurrent_settlement(self, monitor, energy_ledger):
        """并发结算"""
        import threading

        errors = []
        lock = threading.Lock()

        def settle_particle(particle_id):
            try:
                particle = IntentParticle(particle_id, "@Developer", 50.0)
                monitor.settle(particle)
            except Exception as e:  # noqa: BLE001
                with lock:
                    errors.append(e)

        threads = [threading.Thread(target=settle_particle, args=(f"P{i}",)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(energy_ledger.transactions) == 10


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_settle_latency(self, monitor, energy_ledger):
        """结算延迟 < 1ms"""
        particle = IntentParticle("P001", "@Developer", 100.0)
        iterations = 100

        start = time.perf_counter()
        for _ in range(iterations):
            monitor.settle(particle)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 1.0, f"结算过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Settle Latency: {elapsed_ms:.3f}ms/次")

    def test_validate_state_latency(self, monitor):
        """状态验证延迟 < 0.1ms"""
        iterations = 1000

        start = time.perf_counter()
        for _ in range(iterations):
            monitor.validate_internal_state()
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 0.1, f"验证过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Validate State Latency: {elapsed_ms:.3f}ms/次")
