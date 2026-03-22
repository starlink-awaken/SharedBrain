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
# Test Ledger Consume ≡ Test
# 内涵 ≝ {Test, Ledger, Consume}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestLedgerConsume)}
# 功能 ⊢ {Test_Ledger, Ledger_Consume, Consume_Init}
# =============================================================================
import os
from importlib import import_module
from pathlib import Path

import pytest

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

from organs.D_Economy.organs.energy_ledger import EnergyLedger


@pytest.fixture
def ledger(tmp_path):
    os.environ["BOS_ROOT"] = str(tmp_path)
    db_path = str(tmp_path / "organs" / "D-Economy" / "data" / "ACT-metabolic.db")
    # 创建 data 目录
    (tmp_path / "organs" / "D-Economy" / "data").mkdir(parents=True, exist_ok=True)
    return EnergyLedger(db_path=db_path)


def test_ledger_consume_action(ledger):
    """测试 bos://economy/ledger/consume 动作"""
    # 初始余额
    initial_balance = ledger.get_balance()
    consume_amount = 5.0

    # 执行扣费
    result = ledger.call(
        "consume", {"account": "system", "amount": consume_amount, "reason": "test consumption"}
    )

    assert result["success"] is True
    assert result["amount"] == consume_amount

    # 验证余额减少
    new_balance = ledger.get_balance()
    assert new_balance == initial_balance - consume_amount


def test_ledger_consume_insufficient_funds(ledger):
    """测试余额不足时的情况"""
    # 尝试扣除巨额费用
    result = ledger.call(
        "consume", {"account": "system", "amount": 1000000.0, "reason": "huge consumption"}
    )
    assert result["success"] is False
    assert "Insufficient" in result["message"]
