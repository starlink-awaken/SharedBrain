"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: organs/D-Economy/AGENTS.md
Purpose: Energy ledger with idempotency support for duplicate billing prevention
---
"""

from __future__ import annotations

import logging
import os
import sqlite3 as _sqlite3
import weakref
from enum import Enum
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)

from organs.D_Economy.organs.idempotency_manager import IdempotencyManager

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.2.0
Owner: '@Gemini-CLI'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] EU_LEDGER_ATOMICITY"
Summary: '能量账本 (Energy Ledger) v1.2 - 支持物理代谢映射与可配置熔断'
---
"""


class MetabolicMode(Enum):
    STRICT = "strict"  # 余额不足立即熔断 (P0/P1 除外)
    ADVISORY = "advisory"  # 允许负债运行，仅记录警告


class InsufficientEnergyError(Exception):
    def __init__(self, current: float, required: float) -> None:
        super().__init__(
            f"Insufficient EU: current {current}, required {required}. Metabolic starvation triggered."
        )


class _PersistentConn(BaseMembrane):
    """Wraps a sqlite3 connection so that close() is a no-op.

    Used for in-memory databases where the schema must survive across
    multiple get_connection() calls on the same EnergyLedger instance.
    """

    def __init__(self, conn: Any) -> None:
        super().__init__()
        self._conn = conn

    def __getattr__(self, name: str) -> Any:
        return getattr(self._conn, name)

    def close(self) -> None:
        pass  # intentional no-op: keep the in-memory DB alive

    def __enter__(self) -> _PersistentConn:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        if exc_type is None:
            self._conn.commit()
        else:
            self._conn.rollback()
        return False


class EnergyLedger(BaseMembrane):
    """能量代谢的物理执行器官。"""

    TAX_RATE_DEFAULT: float = 1.0
    TAX_RATES: dict = {
        "MEMBRANE_CROSS": 0.5,
        "INTRA_DOMAIN": 0.1,
        "SYSTEM": 0.0,
        "query_by_ref": 0.0,  # 系统内部追踪，不计费 (RFC-001)
    }
    EMERGENCY_ELIGIBLE_OPS: frozenset = frozenset(
        ["EVOLUTION_COMMIT", "GENESIS_REBOOT", "IMMUNITY_AUDIT", "CORE_BOOT"]
    )

    def __init__(self, db_path: str | None = None) -> None:
        # Use short-circuit evaluation to avoid eager filesystem calls when
        # BOS_ECONOMY_DB is explicitly set (e.g. ":memory:" in tests).
        raw_path = (
            db_path
            or os.environ.get("BOS_ECONOMY_DB")
            or str(ProjectPaths.get_db_path("economy", "metabolic.db"))
        )
        # For :memory: databases, keep one persistent connection open for the
        # entire lifetime of this instance. sqlite3 plain ":memory:" creates
        # a separate empty DB on each connect() call, so callers cannot
        # open-and-close connections freely.
        if raw_path == ":memory:":
            _raw_conn = _sqlite3.connect(":memory:", check_same_thread=False)
            _raw_conn.row_factory = _sqlite3.Row
            self._mem_conn: Any = _PersistentConn(_raw_conn)
            self._mem_conn_finalizer: weakref.finalize | None = weakref.finalize(
                self, _raw_conn.close
            )
            self.db_path = ":memory:"  # kept for informational purposes only
        else:
            self._mem_conn = None
            self._mem_conn_finalizer = None
            self.db_path = raw_path
        super().__init__(metadata_path="D-Economy/organs/energy_ledger.py")
        self.mode = MetabolicMode(os.environ.get("BOS_METABOLIC_MODE", "strict").lower())
        self.initialize()

    def close(self) -> None:
        if self._mem_conn_finalizer is not None and self._mem_conn_finalizer.alive:
            self._mem_conn_finalizer()
        self._mem_conn = None

    def _get_connection(self) -> Any:
        if self._mem_conn is not None:
            return self._mem_conn
        return PersistenceProvider.get_connection(self.db_path)

    def initialize(self, initial_balance: float = 100_000.0, force: bool = False) -> None:
        """初始化账本数据库。"""
        schema = """
        CREATE TABLE IF NOT EXISTS eu_ledger (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   REAL    NOT NULL DEFAULT (strftime('%s', 'now')),
            agent_id    TEXT    NOT NULL,
            operation   TEXT    NOT NULL,
            amount      REAL    NOT NULL,
            balance_after REAL  NOT NULL,
            ref_id      TEXT,
            memo        TEXT,
            is_emergency INTEGER NOT NULL DEFAULT 0
        );
        -- 优化性能：复合索引加速按 Agent 统计和按时间排序
        CREATE INDEX IF NOT EXISTS idx_ledger_composite ON eu_ledger(agent_id, id DESC);
        CREATE INDEX IF NOT EXISTS idx_ledger_timestamp ON eu_ledger(timestamp);
        -- Additional indexes for large-ledger performance (agent balance queries)
        CREATE INDEX IF NOT EXISTS idx_transactions_agent_id ON eu_ledger(agent_id);
        CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON eu_ledger(timestamp);
        CREATE INDEX IF NOT EXISTS idx_transactions_agent_time ON eu_ledger(agent_id, timestamp);
        """
        # Use a single connection so that :memory: DBs work correctly.
        # (Each sqlite3.connect(":memory:") is a fresh DB; opening two separate
        # connections would lose the schema created by the first one.)
        conn = self._get_connection()
        try:
            # FIRST: create schema so the table exists before any SELECT
            conn.executescript(schema)

            # [Evolution V4] 支持强制重置（用于测试隔离）
            if force:
                conn.execute("DELETE FROM eu_ledger")

            # THEN: inject genesis Nectar if the ledger is empty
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
        finally:
            conn.close()

    def _handle_consume(self, params: dict[str, Any]) -> dict[str, Any]:
        """处理能量扣除请求。"""
        agent_id = params.get("account") or params.get("agent_id", "UNKNOWN")
        amount = params.get("amount", 0.0)
        operation = params.get("operation", "PHYSICAL_TAX")
        memo = params.get("reason", "")
        ref_id = params.get("ref_id") or params.get("trace_id")  # 支持 ref_id 或 trace_id

        try:
            conn = self._get_connection()
            try:
                with conn:
                    # 获取当前余额
                    row = conn.execute(
                        "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
                    ).fetchone()
                    current_balance = row["balance_after"] if row else 0.0

                    # 熔断检查
                    if self.mode == MetabolicMode.STRICT and (
                        current_balance <= 0 or current_balance < amount
                    ):
                        if operation not in self.EMERGENCY_ELIGIBLE_OPS:
                            raise InsufficientEnergyError(current_balance, amount)

                    new_balance = current_balance - amount
                    conn.execute(
                        "INSERT INTO eu_ledger (agent_id, operation, amount, balance_after, memo, ref_id) VALUES (?, ?, ?, ?, ?, ?)",
                        (agent_id, operation, -amount, new_balance, memo, ref_id),
                    )
                return {
                    "status": "success",
                    "success": True,
                    "amount": amount,
                    "balance": new_balance,
                    "consumed": amount,
                    "ref_id": ref_id,
                }
            finally:
                conn.close()
        except InsufficientEnergyError as e:
            # 余额不足：返回结构化失败响应，而非向上抛出（让调用方可按 result["success"] 分支处理）
            current = self.get_balance()
            return {
                "status": "error",
                "error_type": "STARVATION",
                "success": False,
                "message": str(e),
                "balance": current,
            }
        except (OSError, ValueError, RuntimeError) as e:
            _log.error("deduct_eu failed: %s", e, exc_info=True)
            return {"success": False, "status": "error", "message": str(e)}

    def _handle_query_by_ref(self, params: dict[str, Any]) -> dict[str, Any]:
        """根据 ref_id (trace_id) 查询消耗的总能量。"""
        ref_id = params.get("ref_id") or params.get("trace_id")
        if not ref_id:
            return {"status": "error", "message": "ref_id/trace_id required"}

        try:
            conn = self._get_connection()
            try:
                # 统计该 ref_id 下所有扣费记录的总和（注意 amount 是负数表示支出）
                row = conn.execute(
                    "SELECT SUM(ABS(amount)) as total_consumed FROM eu_ledger WHERE ref_id = ?",
                    (ref_id,),
                ).fetchone()
                total = row["total_consumed"] if row and row["total_consumed"] else 0.0
                return {"status": "success", "total_consumed": total, "ref_id": ref_id}
            finally:
                conn.close()
        except (_sqlite3.Error, OSError, ValueError) as e:
            return {"status": "error", "message": str(e)}

    def deduct_usage(
        self,
        agent_id: str,
        operation: str = "INTENT_EXECUTION",
        ref_id: str = "",
        usage: dict | None = None,
        cost_per_token: float = 0.001,
        apply_dynamic_pricing: bool = False,
    ) -> dict[str, Any]:
        """按 token 用量扣费。usage = {prompt_tokens, completion_tokens}
        若无 token 用量（usage 为空），则退化为固定税率（TAX_RATES 查表）。
        """
        usage = usage or {}
        total_tokens = usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        if total_tokens == 0:
            # 无 token 数据：使用固定税率表（如 MEMBRANE_CROSS = 0.5）
            amount = self.TAX_RATES.get(operation, self.TAX_RATE_DEFAULT)
        else:
            amount = total_tokens * cost_per_token

        if apply_dynamic_pricing:
            # [PB-5] 显式开启时接入 AMM 动态溢价，默认保持固定扣费契约。
            try:
                from organs.D_Economy.organs.amm_controller import DynamicPricingEngine

                premium = DynamicPricingEngine.get_current_unit_price()
                amount = round(amount * premium, 4)
            except ImportError:
                pass

        # 余额不足时直接抛出 InsufficientEnergyError，让调用方感知
        current = self.get_balance()
        if (
            self.mode == MetabolicMode.STRICT
            and current < amount
            and operation not in self.EMERGENCY_ELIGIBLE_OPS
        ):
            raise InsufficientEnergyError(current, amount)
        return self._handle_consume(
            {
                "agent_id": agent_id,
                "amount": amount,
                "operation": operation,
                "reason": f"usage ref={ref_id}",
            }
        )

    def deduct_eu(
        self,
        agent_id: str,
        operation: str = "INTENT_EXECUTION",
        ref_id: str = "",
        amount: float = 1.0,
    ) -> dict[str, Any]:
        """按固定 EU 扣费。"""
        return self._handle_consume(
            {
                "agent_id": agent_id,
                "amount": amount,
                "operation": operation,
                "reason": f"deduct_eu ref={ref_id}",
            }
        )

    def credit_eu(self, amount: float, memo: str = "") -> dict[str, Any]:
        """奖励 EU（正值 = 增加余额；负值 = 扣减余额，可用于强制设定目标余额）。
        修复：移除 abs()，允许负向 credit 作为余额调整手段。
        """
        return self._handle_consume(
            {
                "agent_id": "@System",
                "amount": -amount,  # 正 amount → 增余额；负 amount → 减余额
                "operation": "NECTAR_REWARD",
                "reason": memo,
            }
        )

    def grant_gc_incentive(self, purged_count: int) -> dict[str, Any]:
        """[RFC-029] 为认知清理动作提供 EU 激励奖励。每清理 100 条记录奖励 1 EU。"""
        reward = purged_count / 100.0
        if reward <= 0:
            return {"status": "skipped", "reward": 0.0}

        return self.credit_eu(reward, memo=f"GC_INCENTIVE purged={purged_count}")

    # ── Idempotency integration ────────────────────────────────────────

    def __init__(self, db_path: str | None = None, idempotency_window: float = 10.0) -> None:
        """Initialize the ledger with optional idempotency window.

        Args:
            db_path: Path to the ledger database (or :memory:).
            idempotency_window: Sliding window in seconds for idempotency cache.
        """
        # Temporarily skip BaseMembrane.__init__ to do our own init
        self.metadata_path = "D-Economy/organs/energy_ledger.py"
        self.organ_name = "energy_ledger"
        self.organ_id = "ledger-singleton"
        self.status = "INITIALIZING"
        self.energy_consumed = 0.0

        raw_path = (
            db_path
            or os.environ.get("BOS_ECONOMY_DB")
            or str(ProjectPaths.get_db_path("economy", "metabolic.db"))
        )
        if raw_path == ":memory:":
            _raw_conn = _sqlite3.connect(":memory:", check_same_thread=False)
            _raw_conn.row_factory = _sqlite3.Row
            self._mem_conn: Any = _PersistentConn(_raw_conn)
            self._mem_conn_finalizer: weakref.finalize | None = weakref.finalize(
                self, _raw_conn.close
            )
            self.db_path = ":memory:"
        else:
            self._mem_conn = None
            self._mem_conn_finalizer = None
            self.db_path = raw_path

        # Initialize idempotency manager (sliding window cache)
        self._idempotency = IdempotencyManager(window_seconds=idempotency_window)

        self.mode = MetabolicMode(os.environ.get("BOS_METABOLIC_MODE", "strict").lower())
        self.initialize()

    def record_debit_from_coordinator(
        self,
        amount: float,
        source: str,
        trace_id: str | None = None,
    ) -> dict[str, Any]:
        """
        处理来自 Coordinator 的直接调用 (fallback 路径)。

        关键: 先检查幂等性，防止 EventBus 和 Coordinator 双重计费。
        """
        if trace_id:
            should_process, existing = self._idempotency.check_and_mark(
                trace_id=trace_id,
                source="coordinator",
                amount=amount,
            )

            if not should_process:
                _log.info(
                    "[EnergyLedger] Skipping duplicate (Coordinator): "
                    "trace_id=%s, already processed via %s",
                    trace_id,
                    existing.source if existing else "unknown",
                )
                return {
                    "status": "success",
                    "idempotent": True,
                    "duplicate": True,
                    "trace_id": trace_id,
                    "message": "Already processed via another path",
                }

        return self._record_debit(amount=amount, source=source, trace_id=trace_id)

    def _record_debit(
        self,
        amount: float,
        source: str | None,
        trace_id: str | None,
    ) -> dict[str, Any]:
        """实际记录计费（内部方法）"""
        return self._handle_consume({
            "agent_id": source or "UNKNOWN",
            "amount": amount,
            "operation": "MEMBRANE_PHYSICAL_TAX",
            "reason": f"Energy consumption from {source}, trace={trace_id}",
            "ref_id": trace_id,
        })

    def get_idempotency_stats(self) -> dict[str, Any]:
        """获取幂等性统计信息"""
        return self._idempotency.get_stats()

    # --- 权重动态杠杆 (Phase 4 Task 3) ---

    def adjust_worker_leverage(self, worker_id: str, delta: float) -> bool:
        """
        联动 D-Economy，基于表现自动调整角色的权重参数（Nectar 倍率）。
        delta: 权重变化量 (e.g., +0.1)
        """
        _log.info("🔋 [Economy] 正在调整 Worker %s 的经济杠杆 (Delta: %s)...", worker_id, delta)
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS worker_leverage (
                        worker_id TEXT PRIMARY KEY,
                        leverage_multiplier REAL DEFAULT 1.0,
                        updated_at REAL
                    )
                """
                )

                # Use current time
                import time

                now = time.time()

                conn.execute(
                    """
                    INSERT INTO worker_leverage (worker_id, leverage_multiplier, updated_at)
                    VALUES (?, 1.0 + ?, ?)
                    ON CONFLICT(worker_id) DO UPDATE SET
                        leverage_multiplier = leverage_multiplier + ?,
                        updated_at = ?
                """,
                    (worker_id, delta, now, delta, now),
                )
                conn.commit()
            return True
        except (OSError, RuntimeError, AttributeError) as e:
            _log.error("⚠️ [Economy] 杠杆调整失败: %s", e, exc_info=True)
            return False

    def _handle_balance(self, params: dict[str, Any]) -> dict[str, Any]:
        """Expose the current EU balance through the membrane action contract."""
        return {"status": "success", "success": True, "balance": self.get_balance()}

    def get_balance(self) -> float:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
            ).fetchone()
            return row["balance_after"] if row else 0.0

    def get_all_balances(self) -> dict[str, float]:
        """Return the most-recent balance_after for every agent_id in the ledger.

        Used by EUMonitor to check per-agent EU levels.  The result is a
        best-effort snapshot — not a strict atomic read across all agents.

        Returns:
            Mapping of agent_id → latest balance_after value.
        """
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT agent_id, balance_after
                FROM eu_ledger
                WHERE id IN (
                    SELECT MAX(id) FROM eu_ledger GROUP BY agent_id
                )
                """
            ).fetchall()
        return {row["agent_id"]: row["balance_after"] for row in rows}

    # ------------------------------------------------------------------
    # F4: LLM EU Cost Tracking  (WS-F addition)
    # ------------------------------------------------------------------

    def record_llm_cost(
        self,
        provider: str,
        model: str,
        tokens_used: int,
        cost_eu: float,
        *,
        agent_id: str = "@LLM",
    ) -> dict[str, Any]:
        """Create an EU debit entry for an LLM call.

        Args:
            provider:   LLM provider name, e.g. ``"anthropic"``, ``"openai"``.
            model:      Model identifier, e.g. ``"claude-3-5-sonnet"``.
            tokens_used: Total tokens consumed (prompt + completion).
            cost_eu:    EU cost to debit.
            agent_id:   Agent that triggered the call (default ``@LLM``).

        Returns:
            Result dict from the ledger consume operation, or an error dict
            when the DB is unavailable.
        """
        memo = f"llm_call provider={provider} model={model} tokens={tokens_used}"
        try:
            return self._handle_consume(
                {
                    "agent_id": agent_id,
                    "amount": cost_eu,
                    "operation": "llm_call",
                    "reason": memo,
                }
            )
        except (OSError, RuntimeError, AttributeError) as exc:
            _log.warning("record_llm_cost: DB unavailable, skipping: %s", exc)
            return {"success": False, "status": "db_unavailable", "message": str(exc)}

    def get_llm_cost_summary(self, since_hours: int = 24) -> dict[str, Any]:
        """Return aggregated LLM EU cost totals by provider for the last *since_hours*.

        Args:
            since_hours: Look-back window in hours (default 24).

        Returns:
            Dict with ``total_eu``, ``total_tokens``, ``calls`` (int), and
            ``by_provider`` (mapping of provider name → sub-totals dict).
            Returns an error dict when the DB is unavailable.
        """
        import time

        cutoff = time.time() - since_hours * 3600

        query = """
            SELECT memo, amount
            FROM eu_ledger
            WHERE operation = 'llm_call'
              AND timestamp >= ?
        """
        try:
            with self._get_connection() as conn:
                rows = conn.execute(query, (cutoff,)).fetchall()
        except (OSError, RuntimeError, AttributeError) as exc:
            _log.warning("get_llm_cost_summary: DB unavailable: %s", exc)
            return {"success": False, "status": "db_unavailable", "message": str(exc)}

        total_eu = 0.0
        total_tokens = 0
        calls = 0
        by_provider: dict[str, dict[str, Any]] = {}

        for row in rows:
            memo: str = row["memo"] or ""
            eu_amount = abs(float(row["amount"]))  # stored as negative debit

            # Parse provider from memo: "llm_call provider=X model=Y tokens=Z"
            provider = _parse_memo_field(memo, "provider") or "unknown"
            tokens_str = _parse_memo_field(memo, "tokens") or "0"
            try:
                tokens = int(tokens_str)
            except ValueError:
                tokens = 0

            total_eu += eu_amount
            total_tokens += tokens
            calls += 1

            if provider not in by_provider:
                by_provider[provider] = {"eu": 0.0, "tokens": 0, "calls": 0}
            by_provider[provider]["eu"] += eu_amount
            by_provider[provider]["tokens"] += tokens
            by_provider[provider]["calls"] += 1

        return {
            "success": True,
            "since_hours": since_hours,
            "total_eu": total_eu,
            "total_tokens": total_tokens,
            "calls": calls,
            "by_provider": by_provider,
        }


def _parse_memo_field(memo: str, field_name: str) -> str | None:
    """Extract a ``key=value`` field from a memo string."""
    import re

    match = re.search(rf"{re.escape(field_name)}=(\S+)", memo)
    return match.group(1) if match else None


_LEDGER_SINGLETON: EnergyLedger | None = None


def get_ledger() -> EnergyLedger:
    global _LEDGER_SINGLETON
    if _LEDGER_SINGLETON is None:
        _LEDGER_SINGLETON = EnergyLedger()
    return _LEDGER_SINGLETON


def reset_ledger() -> None:
    """[Test Helper] 强制重置 Ledger 单例。"""
    global _LEDGER_SINGLETON
    if _LEDGER_SINGLETON:
        _LEDGER_SINGLETON.close()
    _LEDGER_SINGLETON = None


class _LedgerProxy:
    def __getattr__(self, name: str) -> Any:
        return getattr(get_ledger(), name)


# Backward-compatible lazy singleton proxy.
Ledger = _LedgerProxy()
