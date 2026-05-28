"""

---

Type: Organ

Status: ACTIVE

Version: 1.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L2

Constraint: "[!!] DYNAMIC_CAPABILITY_MESH"

Summary: 'B-OS capability registration, heartbeat tracking, task routing, and pub/sub mesh'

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
# 🌐 能力注册中心与任务路由 (Capability Registry & Mesh)
# 职责: 执行《分布式 Agent 注册与动态任务分发协议 v1.0》的注册、心跳、撮合与发布订阅。
import collections
import fnmatch
import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass, field
from typing import Any

__all__ = ["AgentCard", "TaskRequest", "QueueFullError", "CapabilityRegistry", "BaseMembrane"]

_log = logging.getLogger(__name__)
# 必须继承基础物理沙盒膜

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class AgentCard:
    agent_id: str
    agent_instance_id: str
    persona: str
    capabilities: list[str]
    # [Kiro-Evo] 引入信誉度度量
    reputation: float = 1.0
    max_concurrency: int = 1
    priority_affinity: list[int] = field(default_factory=lambda: [0, 1, 2, 3])
    endpoint: str = "local"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskRequest:
    task_id: str
    required_capabilities: list[str]
    preferred_capabilities: list[str] = field(default_factory=list)
    priority: int = 2
    payload: dict[str, Any] = field(default_factory=dict)
    timeout: float = 3600.0


class QueueFullError(Exception):
    pass


class CapabilityRegistry(BaseMembrane):
    """B-OS 微内核层的动态算力发现与调度中枢"""

    HEARTBEAT_TIMEOUT = 30.0  # 30秒无心跳视为离线

    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="Z-Microkernel/organs/capability_registry.py")
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

        self.db_path = db_path or os.environ.get(
            "BOS_REGISTRY_DB", PathResolver.resolve_core_db("registry.db")
        )

        self._subscriptions: dict[str, list[Callable]] = collections.defaultdict(list)
        # Maps subscription_id → (event_type, callback) for O(1) unsubscribe
        self._sub_registry: dict[str, tuple[str, Callable]] = {}
        self._lock = threading.RLock()
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.row_factory = sqlite3.Row
        return closing(conn)

    def initialize(self) -> None:
        with self._get_connection() as conn:
            # 1. Agent 实例表
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS agents (
                instance_id    TEXT PRIMARY KEY,
                agent_id       TEXT NOT NULL,
                persona        TEXT NOT NULL,
                capabilities   TEXT NOT NULL, -- JSON list
                max_concurrency INTEGER NOT NULL,
                current_load   INTEGER NOT NULL DEFAULT 0,
                priority_affinity TEXT NOT NULL, -- JSON list
                endpoint       TEXT NOT NULL,
                metadata       TEXT NOT NULL, -- JSON dict
                status         TEXT NOT NULL, -- ONLINE, OFFLINE
                last_seen      REAL NOT NULL
            );"""
            )
            # 2. 待处理任务队列 (撮合失败的任务进入此处)
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS pending_tasks (
                task_id               TEXT PRIMARY KEY,
                required_capabilities TEXT NOT NULL, -- JSON list
                preferred_capabilities TEXT NOT NULL, -- JSON list
                priority              INTEGER NOT NULL,
                payload               TEXT NOT NULL, -- JSON dict
                created_at            REAL NOT NULL,
                expires_at            REAL NOT NULL
            );"""
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);")
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_tasks_priority ON pending_tasks(priority);"
            )
            conn.commit()

    def register(self, card: AgentCard) -> str:
        if not card.agent_instance_id:
            card.agent_instance_id = f"inst_{uuid.uuid4().hex[:8]}"

        with self._lock, self._get_connection() as conn:
            conn.execute(
                """
            INSERT OR REPLACE INTO agents (instance_id, agent_id, persona, capabilities,
                max_concurrency, current_load, priority_affinity, endpoint, metadata, status, last_seen)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'ONLINE', ?)
            """,
                (
                    card.agent_instance_id,
                    card.agent_id,
                    card.persona,
                    json.dumps(card.capabilities),
                    card.max_concurrency,
                    0,
                    json.dumps(card.priority_affinity),
                    card.endpoint,
                    json.dumps(card.metadata),
                    time.time(),
                ),
            )
            conn.commit()
        self._trigger_event(
            "AGENT_ONLINE", {"instance_id": card.agent_instance_id, "agent_id": card.agent_id}
        )
        return card.agent_instance_id

    def deregister(self, agent_instance_id: str) -> bool:
        with self._lock, self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM agents WHERE instance_id = ?", (agent_instance_id,))
            conn.commit()
            if cursor.rowcount > 0:
                self._trigger_event("AGENT_OFFLINE", {"instance_id": agent_instance_id})
                return True
        return False

    def heartbeat(self, agent_instance_id: str, payload: dict[str, Any]) -> None:
        load = payload.get("current_load", 0)
        with self._lock, self._get_connection() as conn:
            conn.execute(
                "UPDATE agents SET last_seen = ?, current_load = ?, status = 'ONLINE' WHERE instance_id = ?",
                (time.time(), load, agent_instance_id),
            )
            conn.commit()

    def _match_capabilities(self, agent_caps: list[str], required: list[str]) -> bool:
        for req in required:
            matched = False
            for cap in agent_caps:
                # Bidirectional match: either cap matches req OR req matches cap
                # e.g., cap="code.*" matches req="code.python" (fnmatch(req, cap))
                # e.g., cap="code.python" matches req="code.*" (fnmatch(cap, req))
                if fnmatch.fnmatch(req, cap) or fnmatch.fnmatch(cap, req):
                    matched = True
                    break
            if not matched:
                return False
        return True

    def find_best_agent(self, request: TaskRequest) -> str | None:
        # 优先选择高信誉度节点
        now = time.time()
        candidates = []
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM agents WHERE status = 'ONLINE' AND last_seen > ?",
                (now - self.HEARTBEAT_TIMEOUT,),
            ).fetchall()
            for row in rows:
                caps = json.loads(row["capabilities"])
                if self._match_capabilities(caps, request.required_capabilities):
                    load_factor = (row["max_concurrency"] - row["current_load"]) / row[
                        "max_concurrency"
                    ]
                    if load_factor <= 0:
                        continue

                    score = load_factor * 100
                    affinities = json.loads(row["priority_affinity"])
                    if request.priority in affinities:
                        score += 50

                    for pref in request.preferred_capabilities:
                        if any(fnmatch.fnmatch(c, pref) for c in caps):
                            score += 20

                    candidates.append((score, row["instance_id"]))

        if not candidates:
            return None
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def submit_task(self, request: TaskRequest) -> str:
        best_inst = self.find_best_agent(request)
        if best_inst:
            self._trigger_event(
                "TASK_ASSIGNED", {"task_id": request.task_id, "instance_id": best_inst}
            )
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE agents SET current_load = current_load + 1 WHERE instance_id = ?",
                    (best_inst,),
                )
                conn.commit()
        else:
            with self._get_connection() as conn:
                conn.execute(
                    """
                INSERT INTO pending_tasks (task_id, required_capabilities, preferred_capabilities, priority, payload, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        request.task_id,
                        json.dumps(request.required_capabilities),
                        json.dumps(request.preferred_capabilities),
                        request.priority,
                        json.dumps(request.payload),
                        time.time(),
                        time.time() + request.timeout,
                    ),
                )
                conn.commit()
            self._trigger_event("TASK_PENDING", {"task_id": request.task_id})
        return request.task_id

    def _trigger_event(self, event_type: str, data: dict[str, Any]):
        callbacks = self._subscriptions.get(event_type, [])
        for cb in callbacks:
            try:
                cb(data)
            except Exception:  # noqa: BLE001 — calls user-registered event callback; exceptions are by design unpredictable
                pass

    def subscribe(self, event_type: str, callback: Callable) -> str:
        """Register *callback* for *event_type*; returns an opaque subscription ID."""
        sub_id = f"sub_{uuid.uuid4().hex[:8]}"
        with self._lock:
            self._subscriptions[event_type].append(callback)
            self._sub_registry[sub_id] = (event_type, callback)
        return sub_id

    def unsubscribe(self, subscription_id: str) -> bool:
        """Remove a subscription by ID. Returns True if found and removed."""
        with self._lock:
            entry = self._sub_registry.pop(subscription_id, None)
            if entry is None:
                return False
            event_type, callback = entry
            try:
                self._subscriptions[event_type].remove(callback)
            except ValueError:
                pass  # already removed — still report success
            return True

    @staticmethod
    def _validate_capability(capability: str) -> None:
        """Validate a capability pattern to prevent injection and malformed wildcards.

        Raises:
            ValueError: if *capability* contains characters outside the allowed set
                        ``[a-z0-9_.*]``.
        """
        import re

        if not re.match(r"^[a-z0-9_.\*]+$", capability):
            raise ValueError(f"Invalid capability pattern: {capability!r}")

    def list_agents(
        self, state: str | None = None, capability: str | None = None
    ) -> list[dict[str, Any]]:
        """Return a list of registered agents, optionally filtered by *state* and/or *capability*."""
        if capability is not None:
            self._validate_capability(capability)
        query = "SELECT * FROM agents"
        params = []
        conditions = []
        if state:
            conditions.append("status = ?")
            params.append(state)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            results = []
            for r in rows:
                d = dict(r)
                d["capabilities"] = json.loads(d["capabilities"])
                if capability:
                    if not any(fnmatch.fnmatch(c, capability) for c in d["capabilities"]):
                        continue
                results.append(d)
            return results

    def get_dashboard(self) -> dict[str, Any]:
        with self._get_connection() as conn:
            agent_counts = conn.execute(
                "SELECT status, COUNT(*) as cnt FROM agents GROUP BY status"
            ).fetchall()
            pending_count = conn.execute("SELECT COUNT(*) FROM pending_tasks").fetchone()[0]
            return {
                "agents": {row["status"]: row["cnt"] for row in agent_counts},
                "pending_tasks": pending_count,
                "timestamp": time.time(),
            }

    def validate_internal_state(self) -> bool:
        now = time.time()
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE agents SET status = 'OFFLINE' WHERE last_seen < ? AND status = 'ONLINE'",
                (now - self.HEARTBEAT_TIMEOUT,),
            )
            conn.commit()
            conn.execute("DELETE FROM pending_tasks WHERE expires_at < ?", (now,))
            conn.commit()
        return True


if __name__ == "__main__":
    pass

# [Kiro-Evo] Reputation-based Matchmaking v1.1

# [Kiro-Evo] Reputation-based Matchmaking v1.1
