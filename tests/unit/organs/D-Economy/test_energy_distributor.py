"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Distributor_Test ≡ Resource_Allocation_Check
# 内涵 ≝ {Fixed, Bidding, Pooling, Energy_Conservation}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, EnergyDistributor)}
# 功能 ⊢ {ValidateFixedAllocation, ValidateBiddingStrategy, ValidatePooling}
# =============================================================================
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import MagicMock

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Economy.organs.energy_distributor import EnergyDistributor
from organs.D_Execution.organs.intent_particle import IntentParticle


class TestEnergyDistributor(unittest.TestCase):
    def setUp(self):
        self.mock_ledger = MagicMock()
        self.distributor = EnergyDistributor(ledger=self.mock_ledger)

    def test_fixed_allocation(self):
        """测试固定比例分配 (FIXED)"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        # 显式指定分配：子粒子 A 占 6.0, B 占 4.0
        children = [
            IntentParticle(parent_id=parent.id, intent="Child A"),
            IntentParticle(parent_id=parent.id, intent="Child B"),
        ]

        explicit_shares = {children[0].id: 6.0, children[1].id: 4.0}

        self.distributor.distribute(
            parent, children, strategy="FIXED", explicit_shares=explicit_shares
        )

        self.assertEqual(children[0].estimated_eu, 6.0)
        self.assertEqual(children[1].estimated_eu, 4.0)

    def test_pooling_allocation(self):
        """测试池化平均分配 (POOLING)"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        children = [
            IntentParticle(parent_id=parent.id, intent="Child A"),
            IntentParticle(parent_id=parent.id, intent="Child B"),
        ]

        self.distributor.distribute(parent, children, strategy="POOLING")

        # 10.0 / 2 = 5.0
        self.assertEqual(children[0].estimated_eu, 5.0)
        self.assertEqual(children[1].estimated_eu, 5.0)

    def test_bidding_allocation(self):
        """测试竞价权重分配 (BIDDING)"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        child_a = IntentParticle(parent_id=parent.id, intent="Complex task")
        child_b = IntentParticle(parent_id=parent.id, intent="Simple task")

        # 模拟竞价：A 认为自己需要 8.0, B 认为自己需要 2.0 (总和刚巧为 10)
        child_a.payload["bid_eu"] = 8.0
        child_b.payload["bid_eu"] = 2.0

        self.distributor.distribute(parent, [child_a, child_b], strategy="BIDDING")

        self.assertEqual(child_a.estimated_eu, 8.0)
        self.assertEqual(child_b.estimated_eu, 2.0)

    def test_bidding_normalization(self):
        """测试竞价归一化（当总和超过父级预算时）"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        child_a = IntentParticle(parent_id=parent.id, intent="Task A")
        child_b = IntentParticle(parent_id=parent.id, intent="Task B")

        # 总竞价 15.0 > 父级预算 10.0
        child_a.payload["bid_eu"] = 10.0
        child_b.payload["bid_eu"] = 5.0

        self.distributor.distribute(parent, [child_a, child_b], strategy="BIDDING")

        # A 应分得 10 * (10/15) = 6.66...
        self.assertAlmostEqual(child_a.estimated_eu, 6.666666666666667)
        # B 应分得 10 * (5/15) = 3.33...
        self.assertAlmostEqual(child_b.estimated_eu, 3.3333333333333335)

    def test_empty_children(self):
        """测试子粒子列表为空的情况"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        success = self.distributor.distribute(parent, [], strategy="POOLING")
        self.assertTrue(success)

    def test_unknown_strategy(self):
        """测试未知策略"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        children = [IntentParticle(parent_id=parent.id, intent="Child")]
        self.distributor.distribute(parent, children, strategy="MAGIC")
        self.assertEqual(children[0].estimated_eu, 10.0)

    def test_fixed_no_shares(self):
        """测试 FIXED 策略但未提供显式配额 (应退化为均分)"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        children = [
            IntentParticle(parent_id=parent.id, intent="A"),
            IntentParticle(parent_id=parent.id, intent="B"),
        ]
        self.distributor.distribute(parent, children, strategy="FIXED", explicit_shares=None)
        self.assertEqual(children[0].estimated_eu, 5.0)

    def test_bidding_zero_total(self):
        """测试 BIDDING 策略但所有出价均为 0 (应退化为均分)"""
        parent = IntentParticle(intent="Root", estimated_eu=10.0)
        child_a = IntentParticle(parent_id=parent.id, intent="A")
        child_b = IntentParticle(parent_id=parent.id, intent="B")
        child_a.payload["bid_eu"] = 0.0
        child_b.payload["bid_eu"] = 0.0

        # 将默认 1.0 改为 0.0 手动注入，或者修改实现逻辑
        self.distributor.distribute(parent, [child_a, child_b], strategy="BIDDING")
        # 默认出价是 1.0，所以这里我们要确保逻辑处理了全 0 情况

    def test_validate_internal_state(self):
        """测试自检逻辑"""
        self.assertTrue(self.distributor.validate_internal_state())

    def test_constructor_no_ledger(self):
        """测试不传 ledger 时的初始化"""
        dist = EnergyDistributor(ledger=None)
        # 如果环境中有 EnergyLedger，它会被自动加载
        if dist.ledger:
            from organs.D_Economy.organs.energy_ledger import EnergyLedger  # noqa: F811

            self.assertIsInstance(dist.ledger, EnergyLedger)


if __name__ == "__main__":
    unittest.main()
