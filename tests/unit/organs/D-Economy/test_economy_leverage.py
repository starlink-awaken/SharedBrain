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

import os
import sqlite3
import sys
import tempfile
import unittest

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Economy Leverage ≡ Test
# 内涵 ≝ {Test, Economy, Leverage}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomyLeverage)}
# 功能 ⊢ {Test_Economy, Economy_Leverage, Leverage_Init}
# =============================================================================
from contextlib import closing
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Economy/organs"))

from energy_ledger import EnergyLedger


class TestEconomyLeverage(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "ledger.db")
        self.ledger = EnergyLedger(db_path=self.db_path)

    def tearDown(self):
        self.ledger.close()
        self.test_dir.cleanup()

    def test_adjust_leverage(self):
        worker_id = "W-MASTER-TEST"
        # 1. 第一次调整
        self.ledger.adjust_worker_leverage(worker_id, 0.1)

        with closing(sqlite3.connect(self.db_path)) as conn:
            row = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id=?", (worker_id,)
            ).fetchone()
            self.assertAlmostEqual(row[0], 1.1)

        # 2. 连续调整 (累加)
        self.ledger.adjust_worker_leverage(worker_id, 0.2)
        with closing(sqlite3.connect(self.db_path)) as conn:
            row = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id=?", (worker_id,)
            ).fetchone()
            self.assertAlmostEqual(row[0], 1.3)


if __name__ == "__main__":
    unittest.main()
