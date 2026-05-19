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
# Test Amm Persistence ≡ Test
# 内涵 ≝ {Test, Amm, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAmmPersistence)}
# 功能 ⊢ {Test_Amm, Amm_Persistence, Persistence_Init}
# =============================================================================

import sqlite3

from organs.D_Economy.organs.amm_controller import AMMPool


def test_amm_persistence_and_recovery(tmp_path):
    """验证 AMMPool 的物理持久化能力与重启恢复。"""
    db_path = str(tmp_path / "economy_state.db")

    # 第一次初始化
    pool1 = AMMPool("NectarTest", reserve_eu=1000.0, reserve_token=1000.0, db_path=db_path)
    assert pool1.reserve_eu == 1000.0

    # 执行一次 Swap，改变池子状态
    pool1.swap_eu_for_token(100.0)

    # 记录此时的真实状态
    saved_eu = pool1.reserve_eu
    saved_token = pool1.reserve_token

    assert saved_eu > 1000.0
    assert saved_token < 1000.0

    # 模拟节点崩溃或重启
    del pool1

    # 第二次初始化，连接到同一个数据库文件
    pool2 = AMMPool("NectarTest", reserve_eu=50.0, reserve_token=50.0, db_path=db_path)

    # 验证是否从数据库恢复了状态，而不是使用了默认的 50.0
    assert pool2.reserve_eu == saved_eu
    assert pool2.reserve_token == saved_token

    # 验证数据库内容
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM amm_pools WHERE token_name='NectarTest'").fetchone()
        assert row is not None
        assert row["reserve_eu"] == saved_eu
