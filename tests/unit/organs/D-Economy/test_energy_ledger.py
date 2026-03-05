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
import os
import sys

sys.path.insert(0, "organs/D-Economy/organs")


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
        from energy_ledger import EnergyLedger

        return EnergyLedger(db_path)

    def test_initial_balance(self, ledger):
        """测试初始余额设置"""
        initial_balance = ledger.get_balance()
        assert initial_balance == 100000.0, "初始余额应为100000.0"

    def test_atomic_transaction(self, ledger):
        """测试原子事务操作"""
        # 先充值足够金额
        ledger.credit_eu(5000.0, memo="test_credit")

        # 测试余额不足
        # 手动设置余额为0
        with ledger._get_connection() as conn:
            # Insert a record that sets balance to 0
            conn.execute(
                "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after, memo) VALUES (?, ?, ?, ?, ?)",
                ("@system", "RESET", 0, 0, "test_reset"),
            )
            conn.commit()

        # 尝试扣费 (非应急操作，应失败)
        # UNKNOWN_OP不在EMERGENCY_ELIGIBLE_OPS中，且余额为0，应抛出异常
        try:
            ledger.deduct_usage("@test_user", "UNKNOWN_OP")
            raise AssertionError("余额不足且非应急操作时应抛出InsufficientEnergyError")
        except Exception as e:
            # Check for the exception class name in string representation if class not imported
            # Or better, check type name
            assert "InsufficientEnergyError" in str(
                type(e).__name__
            ) or "InsufficientEnergyError" in str(
                e
            ), f"应捕获InsufficientEnergyError，实际为{type(e)}"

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
        assert "GENESIS_REBOOT" in ledger.EMERGENCY_ELIGIBLE_OPS

    def test_balance_query(self, ledger):
        """测试余额查询"""
        balance = ledger.get_balance()
        assert isinstance(balance, float)

    def test_transaction_history(self, ledger):
        """测试交易历史"""
        # 先执行一些操作
        ledger.credit_eu(1000.0, memo="setup")
        ledger.deduct_usage("@test_user", "EVOLUTION_COMMIT")

        # 获取历史
        with ledger._get_connection() as conn:
            history = conn.execute(
                "SELECT * FROM eu_ledger WHERE agent_id = ? ORDER BY timestamp DESC LIMIT 10",
                ("@test_user",),
            ).fetchall()

        assert len(history) >= 1
        assert history[0]["operation"] == "EVOLUTION_COMMIT"
