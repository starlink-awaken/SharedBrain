from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os
import sqlite3
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L4
Constraint: "[!!] METABOLIC_CORE"
---
"""

_log = logging.getLogger(__name__)


class EnergyLedger(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="D-Economy/organs/energy_ledger.py")
        self.db_path = Path(
            os.environ.get(
                "BOS_ECONOMY_DB", str(ProjectPaths.get_db_path("economy", "metabolic.db"))
            )
        )
        self._init_db()

    def validate_internal_state(self) -> bool:
        return self.db_path.exists()

    def _init_db(self) -> None:
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass  # May fail in test environments with read-only BOS_ROOT
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            """CREATE TABLE IF NOT EXISTS eu_balance (id INTEGER PRIMARY KEY, balance REAL)"""
        )

        # 物理注入“原初 EU 启动资金” (代谢冷启动解决)
        c.execute("SELECT COUNT(*) FROM eu_balance")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO eu_balance (id, balance) VALUES (1, 100000.0)")
            _log.info("💥 [Economy] 账本实例化完成，注入原初能量: 100000.0 EU")
        conn.commit()
        conn.close()

    def get_balance(self) -> float:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT balance FROM eu_balance WHERE id=1")
        val = c.fetchone()[0]
        conn.close()
        return val

    def consume(self, amount: float, reason: str) -> bool:
        self._constraint_check(f"CONSUME {amount} EU: {reason}")
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE eu_balance SET balance = balance - ? WHERE id=1", (amount,))
        conn.commit()
        conn.close()
        _log.info("💸 [Economy] 消耗 {amount} EU -> {reason}")
        return True


try:
    Ledger = EnergyLedger()
except (sqlite3.Error, OSError, ValueError):
    Ledger = None
