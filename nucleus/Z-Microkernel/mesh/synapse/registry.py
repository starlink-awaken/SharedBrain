from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: AGENTS.md
Layer: L2
Summary: 'Dynamic Synapse Registry - Runtime registration and discovery of ISynapseWorker instances'
Tags:
- synapse
- registry
- discovery
- routing
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Synapse_Registry
# 内涵 ≝ {Register, Discover, Match, Route}
# 外延 ≝ {s | s ∈ Z-Microkernel ∧ manages(s, Synapses)}
# 功能 ⊢ {DynamicRegistration, CapabilityMatching, LoadBalancing, HealthMonitoring}
# =============================================================================
import json
import logging
import os
import sqlite3
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from threading import RLock
from typing import Any

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from nucleus.Z_Spore.interfaces.synapse import (
    AgentCard,
    ISynapseWorker,
    parse_heartbeat_snapshot,
)

__all__ = ["SynapseStatus", "SynapseRecord", "SynapseRegistry", "get_synapse_registry"]

# ---------------------------------------------------------------------------
# Module-level cost-ordering constants — shared by select_for_task() and any
# future callers that need a canonical cost-class priority mapping.
# ---------------------------------------------------------------------------
_COST_ORDER: dict[str, int] = {"low": 0, "medium": 1, "high": 2}
_PERF_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}

_log = logging.getLogger(__name__)


class SynapseStatus(Enum):
    """突触状态"""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    BUSY = "busy"


@dataclass
class SynapseRecord:
    """突触注册记录"""

    synapse_id: str
    instance: ISynapseWorker | None  # None for OFFLINE zombie entries loaded from DB
    agent_card: AgentCard
    registered_at: float
    last_heartbeat: float
    status: SynapseStatus
    total_tasks: int = 0
    failed_tasks: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


class SynapseRegistry:
    """
    突触注册表 - 支持ISynapseWorker的动态注册、发现和健康管理

    功能:
    1. 动态注册/注销突触实例
    2. 基于能力匹配突触
    3. 负载均衡和健康监控
    4. 与CapabilityRegistry集成
    """

    HEARTBEAT_TIMEOUT = 60.0  # 60秒无心跳视为离线

    def __init__(self, db_path: str = None):
        """
        初始化突触注册表

        Args:
            db_path: SQLite数据库路径，用于持久化注册信息
        """
        self._synapses: dict[str, SynapseRecord] = {}  # 内存中的突触实例
        self._lock = RLock()
        bos_root = os.environ.get(
            "BOS_ROOT", str(Path(__file__).parent.parent.parent.parent.parent)
        )
        self.db_path = db_path or str(
            Path(bos_root) / "nucleus" / "Z-Microkernel" / "data" / "synapse_registry.db"
        )

        # ── Observability: operation counters and last-activity timestamp ──
        self._metrics: dict[str, Any] = {
            "operations": 0,
            "errors": 0,
            "last_ts": 0.0,
            "registers": 0,
            "unregisters": 0,
            "discovers": 0,
            "task_selections": 0,
        }

        # 确保数据目录存在
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._ensure_schema()
        try:
            self._load_from_db()
            self._db_available = True
        except RuntimeError:
            _log.warning(
                "Registry DB unavailable at startup; starting with empty in-memory registry"
            )
            self._db_available = False

        _log.info("SynapseRegistry initialized with %d synapses", len(self._synapses))

    def _ensure_schema(self) -> None:
        """确保数据库schema存在"""
        with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            # Schema version 1: initial synapse registry layout.
            # Increment this value (and add migration logic) when the schema changes.
            conn.execute("PRAGMA user_version = 1")
            conn.row_factory = sqlite3.Row

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS synapses (
                    synapse_id TEXT PRIMARY KEY,
                    capabilities TEXT NOT NULL,
                    cost_class TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    max_eu_budget REAL NOT NULL,
                    endpoint TEXT,
                    status TEXT NOT NULL,
                    registered_at REAL NOT NULL,
                    last_heartbeat REAL NOT NULL,
                    total_tasks INTEGER DEFAULT 0,
                    failed_tasks INTEGER DEFAULT 0,
                    metadata TEXT
                )
            """
            )

            # 索引
            conn.execute("CREATE INDEX IF NOT EXISTS idx_status ON synapses(status)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cost_class ON synapses(cost_class)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_capabilities ON synapses(capabilities)")
            conn.commit()

    def _parse_json_field(self, raw: str | None, field_name: str, default: Any) -> Any:
        """安全解析 JSON 字段，失败时返回默认值并记录警告。

        Args:
            raw:        原始 JSON 字符串（可为 None 或空字符串）。
            field_name: 字段名称，仅用于日志输出。
            default:    解析失败或 raw 为空时返回的默认值。

        Returns:
            解析后的 Python 对象，或 default。
        """
        if not raw:
            return default
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError) as e:
            _log.warning("[Registry] JSON parse error for field %s: %s", field_name, e)
            return default

    def _load_from_db(self) -> None:
        """从数据库加载持久化记录（启动时）.

        Live worker objects cannot be reconstructed from the database, so every
        entry is loaded as OFFLINE with ``instance=None`` and flagged with
        ``offline_reason='needs_reregistration'``.  Callers can enumerate these
        with :meth:`get_offline_workers` and reactivate them via
        :meth:`reregister`.
        """
        try:
            with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT * FROM synapses WHERE status != ?", (SynapseStatus.OFFLINE.value,)
                ).fetchall()

                for row in rows:
                    synapse_id = row["synapse_id"]

                    capabilities = self._parse_json_field(row["capabilities"], "capabilities", [])
                    metadata: dict[str, Any] = self._parse_json_field(
                        row["metadata"], "metadata", {}
                    )

                    agent_card = AgentCard(
                        capabilities=capabilities,
                        cost_class=row["cost_class"],
                        mode=row["mode"],
                        max_eu_budget=row["max_eu_budget"],
                    )
                    record = SynapseRecord(
                        synapse_id=synapse_id,
                        instance=None,  # cannot reconstruct live object from DB
                        agent_card=agent_card,
                        registered_at=row["registered_at"],
                        last_heartbeat=row["last_heartbeat"],
                        status=SynapseStatus.OFFLINE,
                        total_tasks=row["total_tasks"],
                        failed_tasks=row["failed_tasks"],
                        metadata={**metadata, "offline_reason": "needs_reregistration"},
                    )
                    self._synapses[synapse_id] = record
                    _log.info(
                        "Loaded persisted synapse %s as OFFLINE (needs re-registration)",
                        synapse_id,
                    )
        except Exception as e:
            _log.warning("Failed to load persisted synapses: %s", e)
            raise RuntimeError(f"Failed to load registry from DB: {e}") from e

    def get_offline_workers(self) -> list[SynapseRecord]:
        """Return persisted but not yet re-registered synapse records.

        Workers become OFFLINE for three reasons:
        1. **Restart / crash**: the process hosting the worker exited; the registry
           loaded its DB entry on startup with ``instance=None``.
        2. **Explicit unregister**: :meth:`unregister` was called (status set to
           OFFLINE in the DB, entry removed from memory).
        3. **Heartbeat timeout**: :meth:`check_health` detected a stale heartbeat.

        All entries returned here carry ``metadata["offline_reason"] ==
        "needs_reregistration"``, set automatically by :meth:`_load_from_db`.
        Pass each such record's ``synapse_id`` to :meth:`reregister` together
        with a fresh ``ISynapseWorker`` instance to bring it back HEALTHY.

        Returns:
            List of OFFLINE SynapseRecord entries whose ``instance`` is ``None``
            and that are awaiting re-registration.
        """
        with self._lock:
            return [
                record
                for record in self._synapses.values()
                if record.status == SynapseStatus.OFFLINE
                and record.instance is None
                and record.metadata.get("offline_reason") == "needs_reregistration"
            ]

    def reregister(self, worker_id: str, new_instance: ISynapseWorker) -> bool:
        """Reactivate an OFFLINE worker with a fresh live instance.

        Used after a restart when a worker comes back online — binds it to the
        previously persisted registration entry and transitions it back to
        HEALTHY so it appears in :meth:`discover` results.

        Args:
            worker_id:    Previously registered synapse_id.
            new_instance: The newly live ISynapseWorker replacing the stale entry.

        Returns:
            True if the worker was successfully re-activated, False if not found.
        """
        with self._lock:
            record = self._synapses.get(worker_id)
            if record is None:
                _log.warning("reregister: unknown worker_id %s", worker_id)
                return False

            record.instance = new_instance
            record.status = SynapseStatus.HEALTHY
            record.last_heartbeat = time.time()
            record.metadata.pop("offline_reason", None)
            self._persist_record(record)
            _log.info("Synapse re-registered: %s", worker_id)
            return True

    def register(
        self, synapse: ISynapseWorker, endpoint: str = None, worker_id: str | None = None
    ) -> str:
        """
        注册突触实例

        Args:
            synapse:   ISynapseWorker实现实例
            endpoint:  可选的端点地址（用于外部突触）
            worker_id: 可选的自定义突触 ID；若不提供则自动生成。
                       长度不得超过 256 个字符。

        Returns:
            synapse_id: 分配的突触ID

        Raises:
            ValueError: 若 ``agent_card.cost_class`` 为空字符串，或
                ``agent_card.capabilities`` 不是 ``list`` 类型，或
                ``worker_id`` 超过 256 个字符。
            sqlite3.Error: 若数据库写入失败（已由 _persist_record 捕获并记录，
                不向上传播）。

        Note - metadata 字段说明:
            ``register()`` 自身不写入 ``offline_reason``。该字段仅由
            :meth:`_load_from_db` 在启动恢复时自动注入，值固定为
            ``'needs_reregistration'``，标识该记录来自持久化层、尚未绑定活跃
            Worker 实例。调用方可通过 :meth:`get_offline_workers` 枚举这些记录
            并通过 :meth:`reregister` 重新激活；激活后该字段会被自动清除。
        """
        # 获取突触描述
        agent_card = synapse.describe()

        # --- Boundary validation ---
        if not agent_card.cost_class:
            raise ValueError("AgentCard.cost_class must not be empty; check synapse.describe()")
        if not isinstance(agent_card.capabilities, list):
            raise ValueError(
                f"AgentCard.capabilities must be a list, got {type(agent_card.capabilities)!r}"
            )
        if worker_id is not None and len(worker_id) > 256:
            raise ValueError("worker_id exceeds 256 chars")

        # 生成唯一ID
        # UUID4 碰撞概率约 1e-18（每 10^13 次注册），对于本系统的预期规模可接受。
        # 若需更强唯一性保证，可改用 uuid.uuid4().hex（128 bit 全量）而非截断8位。
        synapse_id = worker_id or f"syn_{agent_card.cost_class}_{uuid.uuid4().hex[:8]}"

        now = time.time()

        with self._lock:
            # 创建记录
            record = SynapseRecord(
                synapse_id=synapse_id,
                instance=synapse,
                agent_card=agent_card,
                registered_at=now,
                last_heartbeat=now,
                status=SynapseStatus.HEALTHY,
                metadata={"endpoint": endpoint} if endpoint else {},
            )

            self._synapses[synapse_id] = record

            # 持久化到数据库
            self._persist_record(record)

        _log.info(
            "Synapse registered: %s (capabilities=%s, cost_class=%s, mode=%s)",
            synapse_id,
            agent_card.capabilities,
            agent_card.cost_class,
            agent_card.mode,
        )
        with self._lock:
            self._metrics["operations"] += 1
            self._metrics["registers"] += 1
            self._metrics["last_ts"] = time.time()
        return synapse_id

    def unregister(self, synapse_id: str) -> bool:
        """
        注销突触实例

        Args:
            synapse_id: 突触ID

        Returns:
            True if successfully unregistered
        """
        with self._lock:
            if synapse_id not in self._synapses:
                return False

            del self._synapses[synapse_id]
            self._metrics["operations"] += 1
            self._metrics["unregisters"] += 1
            self._metrics["last_ts"] = time.time()

            # Skip persistence for in-memory database
            if self.db_path == ":memory:":
                _log.info("Synapse unregistered: %s", synapse_id)
                return True

            # 更新数据库状态
            with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
                conn.execute(
                    "UPDATE synapses SET status = ? WHERE synapse_id = ?",
                    (SynapseStatus.OFFLINE.value, synapse_id),
                )
                conn.commit()

        _log.info("Synapse unregistered: %s", synapse_id)
        return True

    def quarantine_synapse(self, synapse_id: str) -> bool:
        """
        隔离突触实例（由D-Immunity调用）

        Args:
            synapse_id: 突触ID

        Returns:
            True if successfully quarantined
        """
        with self._lock:
            if synapse_id not in self._synapses:
                return False

            record = self._synapses[synapse_id]
            record.status = SynapseStatus.OFFLINE
            record.metadata["quarantined"] = True

            # Skip persistence for in-memory database
            if self.db_path == ":memory:":
                _log.warning("🛡️ Synapse quarantined: %s", synapse_id)
                return True

            # 更新数据库状态
            with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
                conn.execute(
                    "UPDATE synapses SET status = ?, metadata = ? WHERE synapse_id = ?",
                    (SynapseStatus.OFFLINE.value, json.dumps(record.metadata), synapse_id),
                )
                conn.commit()

        _log.warning("🛡️ Synapse quarantined: %s", synapse_id)
        return True

    def get_synapse(self, synapse_id: str) -> SynapseRecord | None:
        """
        获取突触记录

        Args:
            synapse_id: 突触ID

        Returns:
            SynapseRecord or None
        """
        with self._lock:
            return self._synapses.get(synapse_id)

    def get_instance(self, synapse_id: str) -> ISynapseWorker | None:
        """
        获取突触实例（用于直接调用）

        Args:
            synapse_id: 突触ID

        Returns:
            ISynapseWorker instance or None
        """
        with self._lock:
            record = self._synapses.get(synapse_id)
            return record.instance if record else None

    def discover(
        self,
        required_capabilities: list[str] = None,
        cost_class: str = None,
        mode: str = None,
        min_eu_budget: float = None,
        only_healthy: bool = True,
    ) -> list[SynapseRecord]:
        """
        发现匹配的突触

        Args:
            required_capabilities: 必需的能力列表。若为 None 或空列表，则不按能力过滤，
                                   返回所有满足其余条件的 Worker。
            cost_class:            成本类别过滤 ("low"/"medium"/"high")。
            mode:                  模式过滤 ("active"/"passive")。
            min_eu_budget:         最小EU预算。
            only_healthy:          仅返回健康状态的突触（HEALTHY 或 BUSY）。

        Returns:
            匹配的突触记录列表（按插入顺序，未排序）。

        Raises:
            ValueError: 若 ``required_capabilities`` 列表中包含空字符串
                （``""``），因为空能力标识符无法匹配任何已注册的 Worker。
            无其他异常 — 若 required_capabilities 为 None 或空列表，返回所有
            满足 only_healthy 等条件的 Worker。内部不抛其他异常；若无匹配
            结果则返回空列表。

        Notes:
            O(n) 遍历所有注册的 Worker。能力匹配区分大小写。
        """
        if required_capabilities and "" in required_capabilities:
            raise ValueError("capability is empty string")
        with self._lock:
            results = []

            for record in self._synapses.values():
                card = record.agent_card

                # 过滤健康状态
                if only_healthy and record.status not in [
                    SynapseStatus.HEALTHY,
                    SynapseStatus.BUSY,
                ]:
                    continue

                # 过滤成本类别
                if cost_class and card.cost_class != cost_class:
                    continue

                # 过滤模式
                if mode and card.mode != mode:
                    continue

                # 过滤EU预算
                if min_eu_budget and card.max_eu_budget < min_eu_budget:
                    continue

                # 过滤能力
                if required_capabilities:
                    card_caps = set(card.capabilities)
                    if not all(cap in card_caps for cap in required_capabilities):
                        continue

                results.append(record)

            return results

    def select_for_task(
        self,
        task_type: str,
        eu_budget: float,
        required_capabilities: list[str] = None,
        strategy: str = "cost_optimized",
    ) -> SynapseRecord | None:
        """
        为任务选择最佳突触

        Args:
            task_type: 任务类型
            eu_budget: EU预算
            required_capabilities: 必需能力
            strategy: 选择策略 ("cost_optimized", "performance", "round_robin")

        Returns:
            最佳突触记录或None
        """
        candidates = self.discover(
            required_capabilities=required_capabilities, min_eu_budget=eu_budget, only_healthy=True
        )

        if not candidates:
            _log.warning("No synapse found for task %s with budget %s", task_type, eu_budget)
            return None

        # 过滤掉当前busy的（如果有其他选择）
        non_busy = [c for c in candidates if c.status != SynapseStatus.BUSY]
        if non_busy:
            candidates = non_busy

        # 应用选择策略
        if strategy == "cost_optimized":
            # 选择满足预算的最低成本
            candidates.sort(key=lambda c: _COST_ORDER.get(c.agent_card.cost_class, 999))
        elif strategy == "performance":
            # 选择最高成本（假设更高成本=更好性能）
            candidates.sort(key=lambda c: _PERF_ORDER.get(c.agent_card.cost_class, 999))
        elif strategy == "round_robin":
            # 选择最少任务的
            candidates.sort(key=lambda c: c.total_tasks)

        selected = candidates[0]
        _log.info(
            "Selected synapse %s for task %s (strategy=%s, cost_class=%s)",
            selected.synapse_id,
            task_type,
            strategy,
            selected.agent_card.cost_class,
        )
        return selected

    def update_heartbeat(self, synapse_id: str) -> bool:
        """
        更新突触心跳

        Args:
            synapse_id: 突触ID

        Returns:
            True if successful
        """
        with self._lock:
            if synapse_id not in self._synapses:
                return False

            record = self._synapses[synapse_id]
            record.last_heartbeat = time.time()

            # 如果之前是offline，恢复为healthy
            if record.status == SynapseStatus.OFFLINE:
                record.status = SynapseStatus.HEALTHY

            return True

    def check_health(self, synapse_id: str) -> bool:
        """
        检查突触健康状态

        使用三阶段锁协议：① 持锁读取记录并做廉价检查；② 释放锁后调用
        instance.heartbeat()（避免锁期间 I/O 阻塞）；③ 再次持锁写回状态。

        Args:
            synapse_id: 突触ID

        Returns:
            True if healthy（heartbeat 满足显式契约，且 ``status == "healthy"``）。

        Raises:
            无 — heartbeat() 调用失败时将 Worker 状态标记为 OFFLINE 并通过
            logging.error 记录异常，不向上传播。心跳超时同样仅设置 OFFLINE 状态
            后返回 False。
        """
        # Phase 1: hold lock only to read record + run cheap checks
        with self._lock:
            record = self._synapses.get(synapse_id)
            if not record:
                return False

            # Zombie entry — no live instance, stays OFFLINE
            if record.instance is None:
                record.status = SynapseStatus.OFFLINE
                return False

            # 检查心跳超时
            if time.time() - record.last_heartbeat > self.HEARTBEAT_TIMEOUT:
                record.status = SynapseStatus.OFFLINE
                return False

            # Capture reference to avoid lock holding during I/O
            instance = record.instance

        # Phase 2: call heartbeat *outside* the lock to prevent deadlock
        # (heartbeat implementations may call update_heartbeat → acquire _lock)
        try:
            heartbeat_result = instance.heartbeat()
            snapshot = parse_heartbeat_snapshot(heartbeat_result)
        except Exception as e:  # noqa: BLE001 — calls dynamic heartbeat() on synapse instance; implementation types are unpredictable
            _log.error("Health check failed for %s: %s", synapse_id, e)
            with self._lock:
                rec = self._synapses.get(synapse_id)
                if rec:
                    rec.status = SynapseStatus.OFFLINE
            return False

        next_status = SynapseStatus.DEGRADED
        is_healthy = False
        if snapshot is None:
            payload_keys = (
                sorted(heartbeat_result.keys())
                if isinstance(heartbeat_result, dict)
                else type(heartbeat_result).__name__
            )
            _log.warning(
                "Heartbeat contract mismatch for %s; expected status/current_load/active_tasks, got %s",
                synapse_id,
                payload_keys,
            )
        else:
            if snapshot.status == SynapseStatus.HEALTHY.value:
                next_status = SynapseStatus.HEALTHY
                is_healthy = True
            elif snapshot.status in {SynapseStatus.OFFLINE.value, "inactive"}:
                next_status = SynapseStatus.OFFLINE
            elif snapshot.status == SynapseStatus.BUSY.value:
                next_status = SynapseStatus.BUSY

        # Phase 3: re-acquire lock to write updated status
        with self._lock:
            rec = self._synapses.get(synapse_id)
            if rec:
                rec.status = next_status
                rec.last_heartbeat = time.time()
        return is_healthy

    def check_all_health(self) -> dict[str, bool]:
        """检查所有突触健康状态"""
        with self._lock:
            synapse_ids = list(self._synapses.keys())

        results = {}
        for synapse_id in synapse_ids:
            results[synapse_id] = self.check_health(synapse_id)

        return results

    async def health_check_async(self) -> dict[str, Any]:
        """Async wrapper for check_all_health() to avoid blocking async event loops.

        Runs check_all_health() in a thread-pool executor so that the blocking
        SQLite I/O and heartbeat calls do not stall the running event loop.

        Returns:
            Mapping of synapse_id → healthy (bool), same as check_all_health().

        Raises:
            RuntimeError: If called outside of a running asyncio event loop
                (i.e., ``asyncio.get_running_loop()`` raises ``RuntimeError``).
                This method must be awaited from within an active event loop.
            RuntimeError: If a specific worker_id is not registered in the
                registry at the time of the health check invocation (surfaced
                from the underlying ``check_health`` call when no record is
                found for a given synapse_id).
        """
        import asyncio

        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self.check_all_health)

    def record_task_result(
        self,
        synapse_id: str,
        success: bool,
        task_id: str = "",
        latency_ms: float = 0.0,
    ) -> None:
        """Record the result of a task execution for performance tracking.

        Args:
            synapse_id:  注册时分配的突触 ID（即 ``worker_id``）。
            success:     任务是否成功完成。
            task_id:     可选的任务标识符，用于外部追踪/审计；不写入本地存储。
            latency_ms:  任务执行耗时（毫秒），预留字段，当前不写入 DB。
        """
        with self._lock:
            if synapse_id not in self._synapses:
                return

            record = self._synapses[synapse_id]
            record.total_tasks += 1
            if not success:
                record.failed_tasks += 1

            # Skip persistence for in-memory database
            if self.db_path == ":memory:":
                return

            # 更新数据库
            with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
                conn.execute(
                    """UPDATE synapses
                       SET total_tasks = ?, failed_tasks = ?
                       WHERE synapse_id = ?""",
                    (record.total_tasks, record.failed_tasks, synapse_id),
                )
                conn.commit()

    def list_synapses(self, status: SynapseStatus = None) -> list[dict[str, Any]]:
        """
        列出所有突触

        Args:
            status: 可选的状态过滤

        Returns:
            突触信息列表
        """
        with self._lock:
            results = []
            for record in self._synapses.values():
                if status and record.status != status:
                    continue

                results.append(
                    {
                        "synapse_id": record.synapse_id,
                        "capabilities": record.agent_card.capabilities,
                        "cost_class": record.agent_card.cost_class,
                        "mode": record.agent_card.mode,
                        "max_eu_budget": record.agent_card.max_eu_budget,
                        "status": record.status.value,
                        "registered_at": record.registered_at,
                        "last_heartbeat": record.last_heartbeat,
                        "total_tasks": record.total_tasks,
                        "failed_tasks": record.failed_tasks,
                    }
                )

            return results

    def _persist_record(self, record: SynapseRecord) -> None:
        """持久化记录到数据库"""
        # Skip persistence for in-memory database
        if self.db_path == ":memory:":
            return
        try:
            with managed_connection(sqlite3.connect(self.db_path, timeout=10)) as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO synapses (
                        synapse_id, capabilities, cost_class, mode, max_eu_budget,
                        endpoint, status, registered_at, last_heartbeat,
                        total_tasks, failed_tasks, metadata
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        record.synapse_id,
                        json.dumps(record.agent_card.capabilities),
                        record.agent_card.cost_class,
                        record.agent_card.mode,
                        record.agent_card.max_eu_budget,
                        record.metadata.get("endpoint"),
                        record.status.value,
                        record.registered_at,
                        record.last_heartbeat,
                        record.total_tasks,
                        record.failed_tasks,
                        json.dumps(record.metadata),
                    ),
                )
                conn.commit()
        except (json.JSONDecodeError, ValueError, sqlite3.Error, OSError) as e:
            _log.error("Failed to persist synapse record: %s", e)

    # ── Observability: health_check / describe / heartbeat ─────────────────────

    def health_check(self) -> dict[str, Any]:
        """Return a synchronous health snapshot of this registry.

        Returns a dict with:
            - ``status``: ``"healthy"`` | ``"degraded"``
            - ``total_synapses``: total registered synapses (all statuses)
            - ``healthy_count``: synapses with HEALTHY status
            - ``db_available``: whether the persistence layer is reachable
            - ``metrics``: operation counters (operations, errors, registers, …)
            - ``bos_uri``: canonical BOS-URI for routing
        """
        with self._lock:
            total = len(self._synapses)
            healthy = sum(1 for r in self._synapses.values() if r.status == SynapseStatus.HEALTHY)
            metrics_snapshot = dict(self._metrics)

        db_ok = self._db_available
        overall = "healthy" if db_ok else "degraded"
        return {
            "status": overall,
            "total_synapses": total,
            "healthy_count": healthy,
            "offline_count": total - healthy,
            "db_available": db_ok,
            "metrics": metrics_snapshot,
            "bos_uri": "bos://Z-Microkernel/synapse/registry",
        }

    def describe(self) -> dict[str, Any]:
        """Return capability and identity descriptor for this registry.

        Follows the B-OS organ describe() contract used by the microkernel
        for service-mesh self-discovery.

        Returns:
            dict with name, version, capabilities, bos_uri, and current status.
        """
        with self._lock:
            total = len(self._synapses)

        return {
            "name": "SynapseRegistry",
            "version": "1.0.0",
            "layer": "Z-Microkernel",
            "bos_uri": "bos://Z-Microkernel/synapse/registry",
            "capabilities": [
                "synapse.register",
                "synapse.unregister",
                "synapse.discover",
                "synapse.select_for_task",
                "synapse.health_check",
                "synapse.heartbeat",
            ],
            "total_synapses": total,
            "status": "healthy" if self._db_available else "degraded",
        }

    def heartbeat_registry(self) -> dict[str, Any]:
        """Lightweight liveness probe for the registry itself.

        Distinct from :meth:`check_health` (which probes each worker). This
        method confirms the registry process is alive and exposes core counters
        for external monitors.

        Returns:
            dict with ``alive``, ``total_synapses``, and ``metrics``.
        """
        with self._lock:
            total = len(self._synapses)
            metrics_snapshot = dict(self._metrics)

        return {
            "alive": True,
            "total_synapses": total,
            "metrics": metrics_snapshot,
            "bos_uri": "bos://Z-Microkernel/synapse/registry",
        }


# 全局注册表实例
_global_registry: SynapseRegistry | None = None


def get_synapse_registry(db_path: str = None) -> SynapseRegistry:
    """获取全局突触注册表实例"""
    global _global_registry
    if _global_registry is None:
        _global_registry = SynapseRegistry(db_path)
    return _global_registry
