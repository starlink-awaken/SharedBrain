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
# Test Token Ledger ≡ Test
# 内涵 ≝ {Test, Token, Ledger}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestTokenLedger)}
# 功能 ⊢ {Test_Token, Token_Ledger, Ledger_Init}
# =============================================================================
import os
import tempfile
import unittest
from importlib import import_module
from pathlib import Path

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

from organs.D_Economy.organs.energy_ledger import EnergyLedger, InsufficientEnergyError


class TestTokenLedger(unittest.TestCase):
    def setUp(self):
        self.test_db = tempfile.mktemp(suffix=".db")
        self.ledger = EnergyLedger(db_path=self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_deduct_usage_fixed_tax(self):
        """测试基础固定税率扣费"""
        initial = self.ledger.get_balance()
        # 假设 MEMBRANE_CROSS 税率为 0.5
        self.ledger.deduct_usage("agent-1", "MEMBRANE_CROSS")
        new_balance = self.ledger.get_balance()
        self.assertEqual(new_balance, initial - 0.5)

    def test_deduct_usage_dynamic_tokens(self):
        """测试基于 Token 的动态扣费"""
        initial = self.ledger.get_balance()
        # 设置一个动态费率: 0.001 EU / Token
        # 这里我们需要在实现中支持传入 usage_metadata
        usage = {"prompt_tokens": 100, "completion_tokens": 50}

        # 预期扣费: (100 + 50) * 0.001 = 0.15 EU
        self.ledger.deduct_usage("agent-1", "SCPU_INFERENCE", usage=usage)

        new_balance = self.ledger.get_balance()
        self.assertAlmostEqual(new_balance, initial - 0.15)

    def test_insufficient_energy_token_aware(self):
        """测试 Token 扣费时的能耗不足拦截"""
        current = self.ledger.get_balance()
        self.ledger.credit_eu(-(current - 0.1), memo="Near zero")
        print(f"DEBUG: Balance after credit: {self.ledger.get_balance()}")

        usage = {"prompt_tokens": 200}  # 需要 0.2
        print(f"DEBUG: Expected tax: {200 * 0.001}")
        with self.assertRaises(InsufficientEnergyError):
            self.ledger.deduct_usage("agent-1", "SCPU_INFERENCE", usage=usage)


if __name__ == "__main__":
    unittest.main()
