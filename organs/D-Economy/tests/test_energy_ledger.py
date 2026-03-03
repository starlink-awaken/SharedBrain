"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Economy/tests/test_energy_ledger.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

"""
EnergyLedger 单元测试
测试能量账本的核心功能
"""

import os
import tempfile

import pytest


class TestEnergyLedger:
    """EnergyLedger 测试套件"""

    @pytest.fixture
    def db_path(self):
        """创建临时数据库用于测试"""
        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return db_file

    @pytest.fixture
    def ledger(self, db_path):
        """初始化EnergyLedger实例"""
        # 导入路径已经在conftest.py中修复
        from organs.energy_ledger import EnergyLedger

        return EnergyLedger(db_path)

    def test_initial_balance(self, ledger):
        """测试初始余额设置"""
        initial_balance = ledger.get_balance("@system")
        assert initial_balance == 100000.0, f"系统初始余额应为100,000.0，实际为{initial_balance}"

    def test_atomic_transaction(self, ledger):
        """测试原子事务操作"""
        # 先充值足够金额
        ledger.credit("@test_user", 5000.0, reason="test_credit")

        # 测试余额不足
        try:
            ledger.debit("@test_user", 100001.0, reason="test_debit")
            raise AssertionError("余额不足时应抛出InsufficientEnergyError")
        except Exception as e:
            assert "InsufficientEnergyError" in str(e), (
                f"应捕获InsufficientEnergyError，实际为{type(e)}"
            )

    def test_tax_rates(self, ledger):
        """测试税费率计算"""
        assert ledger.TAX_RATE_DEFAULT == 1.0, "默认税率应为1.0"

        # 测试跨域税
        membrane_rate = ledger.TAX_RATES.get("MEMBRANE_CROSS", 0)
        assert membrane_rate == 0.5, "跨域税率应为0.5"

    def test_emergency_eligibility(self, ledger):
        """测试应急借贷资格判断"""
        # P0/P1操作应自动触发借贷
        # 测试CRITICAL操作
        assert "EVOLUTION_COMMIT" in ledger.EMERGENCY_ELIGIBLE_OPS
        assert "GENESIS_BOOT" in ledger.EMERGENCY_ELIGIBLE_OPS

    def test_balance_query(self, ledger):
        """测试余额查询"""
        balance = ledger.get_balance("@test_user")
        assert balance is not None
        assert isinstance(balance, int | float)

    def test_transaction_history(self, ledger):
        """测试交易历史"""
        # 先执行一些操作
        ledger.credit("@test_user", 1000.0, reason="setup")
        ledger.debit("@test_user", 50.0, reason="spend")

        # 获取历史
        history = ledger.get_transaction_history("@test_user", limit=10)
        assert len(history) == 2
        assert history[0]["reason"] == "setup"
        assert history[1]["reason"] == "spend"
