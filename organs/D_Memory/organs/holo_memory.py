from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import collections
import contextlib
import json
import logging
import math
import os
import threading
import time
from collections.abc import Generator
from dataclasses import dataclass, field
from typing import Any, NamedTuple

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# Lazy import for EventBus to avoid circular dependencies
_event_bus = None


def _get_event_bus() -> object | None:
    global _event_bus
    if _event_bus is None:
        try:
            from nucleus.Z_Microkernel.organs.event_bus import get_event_bus
            _event_bus = get_event_bus()
        except (ImportError, ModuleNotFoundError, AttributeError):
            pass
    return _event_bus


def _publish_memory_forgotten(key: str, reason: str) -> None:
    """Publish MEMORY_FORGOTTEN event when a memory is forgotten."""
    event_bus = _get_event_bus()
    if event_bus is None:
        return
    try:
        from nucleus.Z_Microkernel.organs.event_bus import BosEvent, EventType
        event = BosEvent(
            event_type=EventType.MEMORY_FORGOTTEN,
            source="holo_memory",
            target="excretion",
            payload={"key": key, "reason": reason},
        )
        event_bus.publish_sync(event)
    except (ImportError, ModuleNotFoundError, AttributeError, TypeError):
        pass  # Best-effort


from .fact_graph import get_fact_graph
from .storage_dal import SQLiteError, SQLiteOperationalError, SQLiteRelationalProvider

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
---
Type: Organ
Status: Active
Version: 1.4.0
Owner: '@Claude-Code'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Constraint: "[!!] HOLO_MEMORY_DUAL_STORE"
---
"""
# 🧠 多模态记忆聚合与遗忘模型 (Holo-Memory)
# 职责: 执行《Holo-Memory Protocol v1.0》的 WM/LTM 分级存储与 GC 遗忘机制。

_log = logging.getLogger(__name__)


class _Tombstone(NamedTuple):
    key: str
    reason: str


@dataclass
class MNode:
    key: str
    value: str  # 内容（序列化为 JSON string）
    importance: float = 0.5  # 初始重要性 [0.0, 1.0]
    entropy: float = 0.5  # 信息熵 [0.0, 1.0]
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    access_count: int = 0
    ttl: float = 3600.0
    sacred: bool = False
    tags: list[str] = field(default_factory=list)
    vector: Any = None  # numpy array
    memory_type: str = "task_context"  # 记忆类型: task_context, user_preference, system_knowledge, temporary

    def calculate_weight(self, now: float, lambda_val: float | None = None) -> float:
        """计算节点权值，支持差异化遗忘曲线。"""
        if self.sacred:
            return 1.0
        dt = now - self.last_accessed
        # 如果未指定 lambda，则根据 memory_type 选择差异化衰减率
        if lambda_val is None:
            decay_rates = {
                "task_context": 0.0001,
                "user_preference": 0.00001,
                "system_knowledge": 0.000001,
                "temporary": 0.001,
            }
            lambda_val = decay_rates.get(self.memory_type, 0.0001)
        # V(node, t) = e^(-λ * Δt) * I(node) * (1 - H(node))
        r_t = math.exp(-lambda_val * dt)
        return r_t * self.importance * (1.0 - self.entropy)


class _LRUDict(collections.OrderedDict):
    """OrderedDict with LRU eviction up to maxsize.

    Thread-safety: callers are responsible for external locking when used in
    multi-threaded contexts.  :class:`HoloMemory` protects all accesses with
    ``_wm_lock``.
    """

    def __init__(self, maxsize: int = 1000) -> None:
        super().__init__()
        self.maxsize = maxsize

    def __setitem__(self, key: object, value: object) -> None:
        super().__setitem__(key, value)
        self.move_to_end(key)
        if len(self) > self.maxsize:
            oldest = next(iter(self))
            del self[oldest]

    def __getitem__(self, key: object) -> object:
        value = super().__getitem__(key)
        self.move_to_end(key)
        return value


class HoloMemory(BaseMembrane):
    """负责管理短时工作记忆 (WM) 与 长时固化记忆 (LTM) 的生命周期。

    Structured fact persistence remains owned by FactGraph. The graph-oriented
    helper methods in this class are compatibility shims that delegate to an
    explicit FactGraph seam instead of storing graph state inside HoloMemory.
    """

    _WM_MAX_SIZE: int = int(os.environ.get("BOS_WM_MAX_SIZE", "1000"))
    MAX_WM_SIZE = _WM_MAX_SIZE  # backward-compat alias
    THETA_CONSOLIDATE = 0.4  # WM→LTM 固化的最低权值
    THETA_FORGET = 0.05  # LTM GC 遗忘阈值
    _LTM_SOFT_CAPACITY = 900_000  # LTM 容量软上限，触发渐进式淘汰
    LAMBDA = 0.0001  # Ebbinghaus 遗忘速率（~3h 衰减至 0.7）
    CONSOLIDATE_BATCH_RATIO = 0.5  # 批量固化时保留的比例上限

    # 差异化遗忘速率配置
    DECAY_RATES: dict[str, float] = {
        "task_context": 0.0001,  # ~3h decay to 0.7
        "user_preference": 0.00001,  # ~30h decay to 0.7
        "system_knowledge": 0.000001,  # ~300h decay to 0.7
        "temporary": 0.001,  # ~18min decay to 0.7
    }

    def __init__(
        self,
        db_path: str | None = None,
        fact_graph: Any | None = None,
    ) -> None:
        # BaseMembrane 继承
        super().__init__(metadata_path="D-Memory/organs/holo_memory.py")
        self.db_path = db_path or os.environ.get(
            "BOS_MEMORY_DB", str(ProjectPaths.get_db_path("memory", "memory.db"))
        )
        self._fact_graph = fact_graph
        self._fact_graph_seam = fact_graph
        self._fact_graph_resolver = get_fact_graph
        # Working Memory (WM) — LRU-evicting dict; bounded by _WM_MAX_SIZE
        self._wm: _LRUDict = _LRUDict(maxsize=self._WM_MAX_SIZE)
        self._wm_lock: threading.Lock = threading.Lock()
        # 确保目录存在（仅对文件路径，跳过内存数据库）
        if self.db_path != ":memory:":
            db_dir = os.path.dirname(self.db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
        self.initialize()
        # Flow tracker for monitoring memory transitions (v1.4)
        self._flow_tracker = self.MemoryFlowTracker()

    def _get_fact_graph(self) -> Any:
        """Return the delegated FactGraph owner for structured fact operations."""
        if self._fact_graph_seam is None:
            self._fact_graph_seam = self._fact_graph_resolver()
            self._fact_graph = self._fact_graph_seam
        return self._fact_graph_seam

    def _open_connection(self) -> tuple[SQLiteRelationalProvider, Any]:
        provider = SQLiteRelationalProvider(self.db_path)
        provider.connect()
        conn = provider._conn
        if conn is None:
            raise RuntimeError(f"failed to open holo memory database: {self.db_path}")
        conn.execute("PRAGMA busy_timeout=30000")
        previous_isolation = conn.isolation_level
        conn.isolation_level = None
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except SQLiteOperationalError:
            pass
        conn.isolation_level = previous_isolation
        conn.execute("PRAGMA synchronous=NORMAL")
        return provider, conn

    @contextlib.contextmanager
    def _get_connection(self) -> Generator[Any]:
        provider, conn = self._open_connection()
        try:
            yield conn
        finally:
            provider.disconnect()

    def initialize(self) -> None:
        """初始化 LTM 数据库。"""
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS ltm_nodes (
                key           TEXT    PRIMARY KEY,
                value         TEXT    NOT NULL,
                importance    REAL    NOT NULL DEFAULT 0.5,
                entropy       REAL    NOT NULL DEFAULT 0.5,
                created_at    REAL    NOT NULL,
                last_accessed REAL    NOT NULL,
                access_count  INTEGER NOT NULL DEFAULT 0,
                sacred        INTEGER NOT NULL DEFAULT 0,
                tags          TEXT    NOT NULL DEFAULT '[]',
                vector        BLOB
            );"""
            )
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS ltm_tombstones (
                key        TEXT  NOT NULL,
                deleted_at REAL  NOT NULL DEFAULT (unixepoch('now', 'subsec')),
                reason     TEXT  NOT NULL
            );"""
            )
            conn.execute(
                """
            CREATE VIRTUAL TABLE IF NOT EXISTS ltm_fts USING fts5(
                key UNINDEXED,
                value,
                tags
            );"""
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ltm_importance    ON ltm_nodes(importance);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_ltm_last_accessed ON ltm_nodes(last_accessed);"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_ltm_sacred        ON ltm_nodes(sacred);")
            # Schema migration: add vector column if missing (backward compat)
            existing = {row[1] for row in conn.execute("PRAGMA table_info(ltm_nodes)")}
            if "vector" not in existing:
                conn.execute("ALTER TABLE ltm_nodes ADD COLUMN vector BLOB")
            conn.commit()

    def _calculate_entropy(self, text: str) -> float:
        """归一化香农熵计算。N 取 max(total, 10) 防止短文本熵过高。"""
        if not text:
            return 1.0
        words = text.split()
        if not words:
            return 1.0
        counts = collections.Counter(words)
        total = len(words)
        entropy = 0.0
        for count in counts.values():
            p = count / total
            entropy -= p * math.log2(p)
        # 归一化: H / log2(N)。N 取 max(total, 10) 防止短文本熵过高。
        norm = math.log2(max(total, 10))
        return min(entropy / norm, 1.0)

    def write(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
        memory_type: str = "task_context",
    ) -> None:
        """写入 Working Memory。

        Args:
            memory_type: 记忆类型 (task_context, user_preference, system_knowledge, temporary)
        """
        entropy = self._calculate_entropy(value)
        node = MNode(
            key=key,
            value=value,
            importance=importance,
            entropy=entropy,
            ttl=ttl,
            sacred=sacred,
            tags=tags or [],
            memory_type=memory_type,
        )
        with self._wm_lock:
            self._wm[key] = node

        # 容量管理 — LRU eviction handles hard cap; _batch_consolidate promotes to LTM
        # when WM reaches MAX_WM_SIZE (secondary promotion pathway).
        if len(self._wm) >= self.MAX_WM_SIZE:
            self._batch_consolidate()

    def _batch_consolidate(self) -> None:
        """WM 容量达上限时，按权值排序固化前 CONSOLIDATE_BATCH_RATIO 的节点。"""
        now = time.time()
        keys = list(self._wm.keys())
        keys.sort(key=lambda k: self._wm[k].calculate_weight(now, self.LAMBDA), reverse=True)
        cutoff = int(len(keys) * self.CONSOLIDATE_BATCH_RATIO)
        for k in keys[:cutoff]:
            self.consolidate(k)

    def read(self, key: str) -> str | None:
        """读取记忆（WM 优先，Miss 则查 LTM）。"""
        now = time.time()
        node = self._wm.get(key)
        if node:
            node.last_accessed = now
            node.access_count += 1
            return node.value

        # 查 LTM
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM ltm_nodes WHERE key = ?", (key,)).fetchone()
            if row:
                conn.execute(
                    "UPDATE ltm_nodes SET last_accessed = ?, access_count = access_count + 1 WHERE key = ?",
                    (now, key),
                )
                conn.commit()
                return row["value"]
        return None

    def _persist_to_ltm(self, node: MNode) -> bool:
        """将节点持久化到 LTM（内部方法）。"""
        now = time.time()
        weight = node.calculate_weight(now, self.LAMBDA)
        # 权值低于阈值且非 sacred 则丢弃
        if weight < self.THETA_CONSOLIDATE and not node.sacred:
            self._add_tombstone(node.key, "ttl_expired_low_weight")
            return False

        # Generate embedding if not present
        if node.vector is None:
            try:
                from .embedding_engine import EmbeddingEngine

                engine = EmbeddingEngine()
                node.vector = engine.get_embedding(node.value)
            except ImportError:
                pass

        vector_blob = node.vector.tobytes() if node.vector is not None else None

        with self._get_connection() as conn:
            conn.execute(
                """
            INSERT OR REPLACE INTO ltm_nodes (key, value, importance, entropy, created_at, last_accessed, access_count, sacred, tags, vector)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    node.key,
                    node.value,
                    node.importance,
                    node.entropy,
                    node.created_at,
                    node.last_accessed,
                    node.access_count,
                    1 if node.sacred else 0,
                    json.dumps(node.tags),
                    vector_blob,
                ),
            )

            # Update FTS
            conn.execute("DELETE FROM ltm_fts WHERE key = ?", (node.key,))
            conn.execute(
                "INSERT INTO ltm_fts (key, value, tags) VALUES (?, ?, ?)",
                (node.key, node.value, " ".join(node.tags)),
            )
            conn.commit()
        return True

    def _add_tombstone(self, key: str, reason: str) -> None:
        with self._get_connection() as conn:
            conn.execute("INSERT INTO ltm_tombstones (key, reason) VALUES (?, ?)", (key, reason))
            conn.commit()
        # [Phase 4] Publish MEMORY_FORGOTTEN event for D-Excretion distillation bridge
        _publish_memory_forgotten(key, reason)

    def forget(self, key: str) -> bool:
        """显式遗忘。"""
        found = False
        with self._wm_lock:
            if self._wm.pop(key, None):
                found = True

        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM ltm_nodes WHERE key = ?", (key,))
            if cursor.rowcount > 0:
                found = True
            conn.commit()

        if found:
            self._add_tombstone(key, "explicit")
            with self._get_connection() as conn:
                conn.execute("DELETE FROM ltm_fts WHERE key = ?", (key,))
                conn.commit()
        return found

    # --- Memory Flow Tracker (v1.4) ---
    # 记忆流动监控: 跟踪 WM↔LTM↔GC 的转换事件

    class MemoryFlowTracker:
        """跟踪记忆在各层之间的流动事件。"""

        def __init__(self) -> None:
            # 事件类型: wm→ltm, ltm→gc, wm→gc
            self._events: list[dict] = []
            self._max_events = 10000
            self._lock = threading.Lock()

        def record(
            self,
            event_type: str,
            key: str,
            from_tier: str,
            to_tier: str,
            metadata: dict | None = None,
        ) -> None:
            """记录记忆流动事件。"""
            with self._lock:
                event = {
                    "timestamp": time.time(),
                    "event_type": event_type,
                    "key": key,
                    "from_tier": from_tier,
                    "to_tier": to_tier,
                    "metadata": metadata or {},
                }
                self._events.append(event)
                # 保持事件数量上限
                if len(self._events) > self._max_events:
                    self._events = self._events[-self._max_events // 2:]

        def get_recent_events(self, limit: int = 100) -> list[dict]:
            """获取最近的流动事件。"""
            with self._lock:
                return list(self._events[-limit:])

        def get_stats(self) -> dict:
            """获取流动统计。"""
            with self._lock:
                now = time.time()
                # 按事件类型统计
                stats = {
                    "total_events": len(self._events),
                    "by_type": {},
                    "by_tier_transition": {},
                    "last_24h": {},
                }
                # 24小时前的时间戳
                day_ago = now - 86400
                for event in self._events:
                    # 按类型统计
                    event_type = event["event_type"]
                    stats["by_type"][event_type] = stats["by_type"].get(event_type, 0) + 1
                    # 按层级转换统计
                    transition = f"{event['from_tier']}→{event['to_tier']}"
                    stats["by_tier_transition"][transition] = (
                        stats["by_tier_transition"].get(transition, 0) + 1
                    )
                    # 24小时内统计
                    if event["timestamp"] >= day_ago:
                        stats["last_24h"][event_type] = (
                            stats["last_24h"].get(event_type, 0) + 1
                        )
                return stats

        def clear(self) -> None:
            """清空所有事件。"""
            with self._lock:
                self._events.clear()

    # Flow tracker instance (v1.4)
    _flow_tracker: MemoryFlowTracker

    def record_flow(
        self,
        event_type: str,
        key: str,
        from_tier: str,
        to_tier: str,
        metadata: dict | None = None,
    ) -> None:
        """记录记忆流动事件。"""
        self._flow_tracker.record(event_type, key, from_tier, to_tier, metadata)

    def get_flow_stats(self) -> dict:
        """获取记忆流动统计。"""
        return self._flow_tracker.get_stats()

    def get_flow_events(self, limit: int = 100) -> list[dict]:
        """获取最近的流动事件。"""
        return self._flow_tracker.get_recent_events(limit)

    def _default_consolidate(self) -> dict[str, Any]:
        """真正的 Ebbinghaus 遗忘曲线驱动的 WM→LTM 迁移。

        对 WM 中的每个节点：
        - 计算 Ebbinghaus 保留率 R(t) = e^(-λ·Δt)
        - 计算当前权值 W = R(t) * importance * (1 - entropy)
        - W >= THETA_CONSOLIDATE → 迁移到 LTM（从 WM 移除）
        - W < THETA_CONSOLIDATE → 保留在 WM（短期活跃）

        迁移后运行 GC 清理 LTM 中低于 THETA_FORGET 的节点。

        Returns:
            dict with consolidation and GC stats
        """
        import time as _time

        now = _time.time()
        wm_keys = list(self._wm.keys())

        consolidated = 0
        skipped = 0
        failed = 0

        for key in wm_keys:
            node = self._wm.get(key)
            if node is None:
                continue

            # 计算 Ebbinghaus 保留率
            weight = node.calculate_weight(now)
            if weight >= self.THETA_CONSOLIDATE and not node.sacred:
                # 真实迁移：固化到 LTM 后从 WM 移除
                success = self.consolidate(key)
                if success:
                    consolidated += 1
                else:
                    failed += 1
            else:
                skipped += 1

        # GC: 清理 LTM 中低于遗忘阈值的节点
        gc_result = self.run_gc()

        result = {
            "wm_size_before": len(wm_keys),
            "wm_keys_evaluated": len(wm_keys),
            "consolidated_to_ltm": consolidated,
            "skipped_wm": skipped,
            "consolidate_failed": failed,
            "gc_deleted": gc_result.get("deleted", 0),
            "gc_remaining": gc_result.get("remaining", 0),
            "gc_duration_ms": gc_result.get("duration_ms", 0),
        }

        _log.info(
            "[HoloMemory] Consolidation cycle: %d→LTM, %d skipped, "
            "GC deleted %d, remaining %d",
            consolidated,
            skipped,
            result["gc_deleted"],
            result["gc_remaining"],
        )
        return result

    def _persist_wm_node_to_ltm(self, key: str) -> tuple[bool, MNode | None]:
        """Persist a WM node without dropping it on LTM write failure."""
        with self._wm_lock:
            node = self._wm.get(key)
        if node is None:
            return False, None

        success = self._persist_to_ltm(node)
        if not success:
            return False, node

        with self._wm_lock:
            current = self._wm.get(key)
            if current is node:
                self._wm.pop(key, None)
        return True, node

    # 修改 consolidate 方法来触发流动追踪
    def consolidate(self, key: str) -> bool:
        """固化 WM 节点至 LTM。"""
        success, node = self._persist_wm_node_to_ltm(key)
        if not success or node is None:
            return False
        # 记录流动事件
        self._flow_tracker.record(
            event_type="consolidate",
            key=key,
            from_tier="wm",
            to_tier="ltm",
            metadata={"importance": node.importance},
        )
        return True

    # 修改 _auto_consolidate 方法来触发流动追踪
    def _auto_consolidate(self, key: str) -> None:
        """自动固化: 静默尝试将节点固化到 LTM，失败不影响主流程。"""
        try:
            success, node = self._persist_wm_node_to_ltm(key)
            if node is None:
                return
            # 记录流动事件
            if success:
                self._flow_tracker.record(
                    event_type="auto_consolidate",
                    key=key,
                    from_tier="wm",
                    to_tier="ltm",
                    metadata={"importance": node.importance, "success": success},
                )
                _log.debug("🧠 [HoloMemory] Auto-consolidated: %s", key)
        except Exception as exc:  # noqa: BLE001
            # 静默失败，不影响主流程
            _log.warning("🧠 [HoloMemory] Auto-consolidate failed for %s: %s", key, exc)

    # 修改 run_gc 方法来触发流动追踪
    def run_gc(self) -> dict[str, Any]:
        """垃圾回收。"""
        start_time = time.time()
        deleted_count = 0
        now = time.time()
        gc_keys = []  # 收集被 GC 的 key

        with self._get_connection() as conn:
            # Round 1: 权值失效清理
            rows = conn.execute(
                "SELECT key, importance, entropy, last_accessed, sacred FROM ltm_nodes"
            ).fetchall()
            for row in rows:
                if row["sacred"]:
                    continue
                dt = now - row["last_accessed"]
                v = math.exp(-self.LAMBDA * dt) * row["importance"] * (1.0 - row["entropy"])
                if v < self.THETA_FORGET:
                    gc_keys.append(row["key"])
                    conn.execute("DELETE FROM ltm_nodes WHERE key = ?", (row["key"],))
                    conn.execute(
                        "INSERT INTO ltm_tombstones (key, reason) VALUES (?, ?)",
                        (row["key"], "gc_round1"),
                    )
                    deleted_count += 1
            conn.commit()

            # Round 2: 容量强制清理
            count_row = conn.execute("SELECT COUNT(*) as cnt FROM ltm_nodes").fetchone()
            current_count = count_row["cnt"]
            if current_count > self._LTM_SOFT_CAPACITY:
                to_delete_num = int(current_count * 0.1)
                rows = conn.execute(
                    "SELECT key FROM ltm_nodes WHERE sacred = 0 ORDER BY last_accessed ASC LIMIT ?",
                    (to_delete_num,),
                ).fetchall()
                for row in rows:
                    gc_keys.append(row["key"])
                conn.execute(
                    "DELETE FROM ltm_nodes WHERE sacred = 0 ORDER BY last_accessed ASC LIMIT ?",
                    (to_delete_num,),
                )
                deleted_count += to_delete_num
                conn.commit()

            remaining = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()[0]

        # 记录 GC 流动事件
        for key in gc_keys:
            self._flow_tracker.record(
                event_type="gc",
                key=key,
                from_tier="ltm",
                to_tier="gc",
                metadata={"reason": "weight_below_threshold"},
            )

        return {
            "deleted": deleted_count,
            "remaining": remaining,
            "duration_ms": (time.time() - start_time) * 1000,
            "gc_keys_count": len(gc_keys),
        }

    def get_stats(self) -> dict[str, Any]:
        with self._get_connection() as conn:
            ltm_count = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()[0]
        wm_size = len(self._wm)
        wm_max = self._wm.maxsize
        return {
            "wm_size": wm_size,
            "wm_max_size": wm_max,
            "wm_usage_pct": round(wm_size / wm_max * 100, 1),
            "ltm_size": ltm_count,
            "max_wm": self.MAX_WM_SIZE,  # backward-compat
        }

    def validate_internal_state(self) -> bool:
        with self._get_connection() as conn:
            res = conn.execute("PRAGMA integrity_check").fetchone()[0]
            return res == "ok"

    # --- 事实图谱 (Fact Graph) 集成 ---

    def extract_and_store_facts(self, source_text: str, source_uri: str) -> int:
        """
        从文本中提取三元组并委托 FactGraph 存入结构化事实。
        注意：此处为快速落地，目前支持处理预格式化的 JSON 数组 `[{"sub": "A", "pred": "B", "obj": "C"}]`。
        如果接入真实的 LLM Gateway，可以在此进行 NLP 抽取。
        """
        facts_added = 0
        fact_graph = self._get_fact_graph()
        try:
            # 尝试作为 JSON 解析
            data = json.loads(source_text)
            if isinstance(data, list):
                for item in data:
                    if "sub" in item and "pred" in item and "obj" in item:
                        metadata = {"source_uri": source_uri, **item.get("metadata", {})}
                        fact_graph.add_fact(item["sub"], item["pred"], item["obj"], metadata)
                        facts_added += 1
        except json.JSONDecodeError:
            # 如果不是 JSON，暂时回退（需要 LLM 抽取）
            pass

        return facts_added

    def query_graph(
        self, start_entity: str, max_depth: int = 2, direction: str = "forward"
    ) -> list[dict[str, Any]]:
        """执行 FactGraph 的递归查询（HoloMemory 不拥有图谱存储）。"""
        return self._get_fact_graph().recursive_query(
            start_entity,
            max_depth=max_depth,
            direction=direction,
        )

    def keyword_search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """Full-text search using FTS5."""
        with self._get_connection() as conn:
            # Use simple query syntax for FTS5
            # Replace spaces with AND to match all words
            fts_query = " AND ".join([f'"{w}"' for w in query.split() if w.strip()])
            if not fts_query:
                return []

            try:
                rows = conn.execute(
                    """
                    SELECT n.key, n.value, n.importance, n.entropy, n.sacred, f.rank
                    FROM ltm_fts f
                    JOIN ltm_nodes n ON f.key = n.key
                    WHERE ltm_fts MATCH ?
                    ORDER BY f.rank
                    LIMIT ?
                    """,
                    (fts_query, limit),
                ).fetchall()
            except SQLiteOperationalError:
                _log.info("⚠️ [HoloMemory] FTS search error: {e}")
                return []

            # Update access count
            if rows:
                now = time.time()
                for r in rows:
                    conn.execute(
                        "UPDATE ltm_nodes SET last_accessed = ?, access_count = access_count + 1 WHERE key = ?",
                        (now, r["key"]),
                    )
                conn.commit()

            return [dict(r) for r in rows]

    def semantic_search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """Vector similarity search using sentence-transformers."""
        try:
            import numpy as np

            from .embedding_engine import EmbeddingEngine
        except ImportError:
            _log.info("⚠️ [HoloMemory] semantic_search requires numpy and embedding_engine.")
            return []

        engine = EmbeddingEngine()
        query_vec = engine.get_embedding(query)
        if query_vec is None:
            return []

        with self._wm_lock:
            with self._get_connection() as conn:
                rows = conn.execute(
                    "SELECT key, value, vector, importance, entropy, sacred FROM ltm_nodes WHERE vector IS NOT NULL"
                ).fetchall()

        results = []
        for r in rows:
            vec_bytes = r["vector"]
            if not vec_bytes:
                continue
            node_vec = np.frombuffer(vec_bytes, dtype=np.float32)

            # Cosine similarity
            norm_q = np.linalg.norm(query_vec)
            norm_n = np.linalg.norm(node_vec)
            if norm_q == 0 or norm_n == 0:
                continue
            similarity = np.dot(query_vec, node_vec) / (norm_q * norm_n)

            # Convert sqlite3.Row to dict and remove vector to save memory in response
            r_dict = dict(r)
            del r_dict["vector"]
            r_dict["similarity"] = float(similarity)
            results.append((similarity, r_dict))

        results.sort(key=lambda x: x[0], reverse=True)
        top_results = [r[1] for r in results[:limit]]

        # Update access count
        if top_results:
            now = time.time()
            with self._get_connection() as conn:
                for r in top_results:
                    conn.execute(
                        "UPDATE ltm_nodes SET last_accessed = ?, access_count = access_count + 1 WHERE key = ?",
                        (now, r["key"]),
                    )
                conn.commit()

        return top_results

    # --- Public test-friendly API ---

    def wm_store(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        sacred: bool = False,
        ttl: float = 3600.0,
        auto_consolidate: bool = True,
        memory_type: str = "task_context",
    ) -> None:
        """写入工作记忆，覆写时对低重要性旧节点执行 GC 墓碑化。

        Args:
            key: 记忆键
            value: 记忆值
            importance: 重要性 [0.0, 1.0]
            sacred: 是否为神圣记忆（永不删除）
            ttl: 生存时间（秒）
            auto_consolidate: 是否在 importance >= THETA_CONSOLIDATE 时自动固化到 LTM
            memory_type: 记忆类型 (task_context, user_preference, system_knowledge, temporary)
        """
        existing = self._wm.get(key)
        if existing is not None and existing.importance < self.THETA_CONSOLIDATE:
            self._add_tombstone(key, "GC_LOW_IMPORTANCE")
        self.write(key, value, importance=importance, sacred=sacred, ttl=ttl, memory_type=memory_type)

        # 自动固化: 当重要性 >= 阈值时自动固化到 LTM
        if auto_consolidate and importance >= self.THETA_CONSOLIDATE and not sacred:
            self._auto_consolidate(key)

    def wm_retrieve(self, key: str) -> str | None:
        """读取工作记忆。"""
        return self.read(key)

    def consolidate_to_ltm(self) -> None:
        """将所有 WM 节点固化到 LTM。"""
        keys = list(self._wm.keys())
        for k in keys:
            self.consolidate(k)

    def is_consolidated(self, key: str) -> bool:
        """如果 key 不在 WM 中（已固化或从未存在），返回 True。"""
        return key not in self._wm

    def forget_step(self) -> None:
        """一次遗忘步骤：所有 WM 节点重要性衰减 0.1，access_count +1。"""
        for node in self._wm.values():
            node.importance = max(0.0, node.importance - 0.1)
            node.access_count += 1

    def get_node(self, key: str) -> MNode | None:
        """返回 WM 中的 MNode，不存在则返回 None。"""
        return self._wm.get(key)

    def get_tombstone(self, key: str) -> _Tombstone | None:
        """查询最新墓碑记录。"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT key, reason FROM ltm_tombstones WHERE key = ? ORDER BY deleted_at DESC LIMIT 1",
                (key,),
            ).fetchone()
            if row:
                return _Tombstone(key=row["key"], reason=row["reason"])
        return None

    def health_check(self) -> dict:
        """Return operational health metrics for this memory organ."""
        wm_size = len(self._wm)
        wm_capacity = self._wm.maxsize if hasattr(self._wm, "maxsize") else 1000
        ltm_available = False
        ltm_node_count = 0
        tombstone_count = 0
        try:
            with self._get_connection() as conn:
                row = conn.execute("SELECT COUNT(*) FROM ltm_nodes").fetchone()
                ltm_node_count = row[0] if row else 0
                ts_row = conn.execute("SELECT COUNT(*) FROM ltm_tombstones").fetchone()
                tombstone_count = ts_row[0] if ts_row else 0
                ltm_available = True
        except SQLiteError:
            ltm_available = False
        return {
            "status": "healthy",
            "working_memory_used": wm_size,
            "working_memory_capacity": wm_capacity,
            "working_memory_utilization": round(wm_size / wm_capacity, 3) if wm_capacity else 0,
            "ltm_available": ltm_available,
            "ltm_node_count": ltm_node_count,
            "tombstone_count": tombstone_count,
        }


if __name__ == "__main__":
    pass
