"""

---

Type: Organ

Status: ACTIVE

Version: 1.1.0

Owner: '@Claude-Code'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] EU_LEDGER_ATOMICITY"

Summary: 'Atomic EU energy accounting — deduction, credit, emergency loans, and ledger integrity'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🔋 能量账本 (Energy Ledger)
# 职责: 执行《EU 代谢数学模型 v1.0》的扣税、充值与借贷逻辑。
import logging
import os
import sqlite3

from nucleus.Z_Spore.init.paths import ProjectPaths

_log = logging.getLogger(__name__)

__all__ = ["InsufficientEnergyError", "LedgerLockTimeoutError", "EnergyLedger"]
# 必须继承基础物理沙盒膜

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


# --- 异常定义 ---
class InsufficientEnergyError(Exception):
    def __init__(self, current: float, required: float):
        super().__init__(f"EU Exhausted: current {current}, required {required}")


class LedgerLockTimeoutError(Exception):
    pass


class EnergyLedger(BaseMembrane):
    """能量代谢的物理执行器官。

    实现《EU 代谢数学模型 v1.0》的全部协议：
    - 原子化扣税（BEGIN IMMEDIATE + WAL）
    - 代谢降级（B < 10,000 EU → 20% 附加税 + 低优先级拦截）
    - 应急借贷（P0/P1 操作自动触发）
    - 内部一致性校验（validate_internal_state）
    """

    # 各操作 EU 税率（单位: EU/次）
    TAX_RATES: dict[str, float] = {
        "MEMBRANE_CROSS": 0.5,
        "SCPU_SUMMARY": 2.0,
        "SCPU_FULL_INFERENCE": 10.0,
        "DB_WRITE": 0.1,
        "DB_READ": 0.01,
        "EVOLUTION_COMMIT": 50.0,
        "GENESIS_REBOOT": 500.0,
    }
    TAX_RATE_DEFAULT = 1.0

    # 代谢降级触发余额阈值
    METABOLIC_DOWNGRADE_THRESHOLD = 10_000.0
    METABOLIC_SURCHARGE_RATE = 1.2  # 20% 附加税

    # 应急借贷资格（P0/P1 操作）
    EMERGENCY_ELIGIBLE_OPS = frozenset(
        ["EVOLUTION_COMMIT", "GENESIS_REBOOT", "SCPU_FULL_INFERENCE", "SCPU_SUMMARY"]
    )
    EMERGENCY_LOAN_MULTIPLIER = 10.0
    EMERGENCY_LOAN_MIN = 1000.0

    # 低优先级操作（降级时被拦截）
    LOW_PRIORITY_OPS = frozenset(["MEMBRANE_CROSS", "DB_WRITE", "DB_READ"])

    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.environ.get(
            "BOS_ECONOMY_DB", str(ProjectPaths.get_db_path("economy", "metabolic.db"))
        )
        # BaseMembrane.__init__ 接收 metadata_path
        super().__init__(metadata_path="D-Economy/organs/energy_ledger.py")
        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self, initial_balance: float = 100_000.0) -> None:
        """初始化账本数据库。"""
        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                # 1. 创建表 (依据 Kiro 的 Schema)
                conn.execute(
                    """
                CREATE TABLE IF NOT EXISTS eu_ledger (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp   REAL    NOT NULL DEFAULT (unixepoch('now', 'subsec')),
                    agent_id    TEXT    NOT NULL,
                    operation   TEXT    NOT NULL,
                    amount      REAL    NOT NULL,
                    balance_after REAL  NOT NULL,
                    ref_id      TEXT,
                    memo        TEXT,
                    is_emergency INTEGER NOT NULL DEFAULT 0
                );"""
                )
                # [RFC-031] eu_balance_snapshot 预留用于性能快照，当前版本不执行物理写入以维持 L0 轻量级。
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS eu_balance_snapshot ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "timestamp REAL NOT NULL DEFAULT (unixepoch('now', 'subsec')), "
                    "balance REAL NOT NULL, "
                    "ledger_id INTEGER NOT NULL REFERENCES eu_ledger(id));"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS eu_loan_registry ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "issued_at REAL NOT NULL DEFAULT (unixepoch('now', 'subsec')), "
                    "amount REAL NOT NULL, reason TEXT NOT NULL, "
                    "repaid INTEGER NOT NULL DEFAULT 0, repaid_at REAL);"
                )

                # 索引
                conn.execute("CREATE INDEX IF NOT EXISTS idx_ledger_agent ON eu_ledger(agent_id);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_ledger_time ON eu_ledger(timestamp);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_ledger_op ON eu_ledger(operation);")

                # 2. 检查是否需要注入创世 Nectar
                cursor = conn.execute("SELECT COUNT(*) FROM eu_ledger")
                if cursor.fetchone()[0] == 0:
                    conn.execute(
                        "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after, memo) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            "@Prime",
                            "GENESIS_INJECTION",
                            initial_balance,
                            initial_balance,
                            "Genesis Nectar",
                        ),
                    )
                conn.commit()
            except Exception:  # noqa: BLE001
                conn.rollback()
                raise

    def _get_tax_rate(self, operation: str) -> float:
        """返回操作对应的基础税率（EU/次）。未知操作使用默认税率。"""
        return self.TAX_RATES.get(operation, self.TAX_RATE_DEFAULT)

    def deduct_eu(self, agent_id: str, operation: str, ref_id: str | None = None) -> float:
        tax = self._get_tax_rate(operation)

        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                # 获取当前余额
                row = conn.execute(
                    "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
                ).fetchone()
                current_balance = row["balance_after"] if row else 0.0

                # 代谢降级判断 (B < 10,000)
                if current_balance < self.METABOLIC_DOWNGRADE_THRESHOLD:
                    tax *= self.METABOLIC_SURCHARGE_RATE
                    if operation in self.LOW_PRIORITY_OPS:
                        raise InsufficientEnergyError(current_balance, tax)

                is_emergency = 0
                if current_balance < tax:
                    # 应急借贷协议（仅 P0/P1 资格操作）
                    if operation in self.EMERGENCY_ELIGIBLE_OPS:
                        loan_amount = max(
                            tax * self.EMERGENCY_LOAN_MULTIPLIER, self.EMERGENCY_LOAN_MIN
                        )
                        conn.execute(
                            "INSERT INTO eu_loan_registry (amount, reason) VALUES (?, ?)",
                            (loan_amount, f"Emergency loan for {operation}"),
                        )
                        current_balance += loan_amount
                        is_emergency = 1
                    else:
                        raise InsufficientEnergyError(current_balance, tax)

                new_balance = current_balance - tax
                conn.execute(
                    "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after, ref_id, is_emergency) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (agent_id, operation, -tax, new_balance, ref_id, is_emergency),
                )
                conn.commit()
                return new_balance
            except Exception:  # noqa: BLE001
                conn.rollback()
                raise

    def credit_eu(self, amount: float, memo: str = "Nectar injection") -> float:
        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
                ).fetchone()
                current_balance = row["balance_after"] if row else 0.0
                new_balance = current_balance + amount
                conn.execute(
                    "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after, memo) "
                    "VALUES (?, ?, ?, ?, ?)",
                    ("@Prime", "CREDIT", amount, new_balance, memo),
                )
                conn.commit()
                return new_balance
            except Exception:  # noqa: BLE001
                conn.rollback()
                raise

    def get_balance(self) -> float:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
            ).fetchone()
            return row["balance_after"] if row else 0.0

    def get_ledger_history(self, agent_id: str | None = None, limit: int = 100) -> list[dict]:
        query = "SELECT * FROM eu_ledger"
        params = []
        if agent_id:
            query += " WHERE agent_id = ?"
            params.append(agent_id)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def validate_internal_state(self) -> bool:
        """校验账本内部一致性：当前余额应等于所有流水 amount 的总和。"""
        with self._get_connection() as conn:
            # 1. 校验余额快照与流水聚合一致性
            row = conn.execute(
                "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if not row:
                return True
            current_balance = row["balance_after"]

            sum_row = conn.execute("SELECT SUM(amount) as total FROM eu_ledger").fetchone()
            total_sum = sum_row["total"] or 0.0

            return abs(current_balance - total_sum) < 0.0001


if __name__ == "__main__":
    pass
