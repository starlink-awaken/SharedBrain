from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Bridge
Status: ACTIVE
Version: 1.1.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L2
Constraint: "[!!] BOS_AGENT_ROUTER_BRIDGE"
Summary: 'BOS Agent Router 桥接器 - 连接 MCP BOS Agent Router 服务器，实现 Agent 间消息路由及节点发现'
Tags:
- bridge
- mcp
- agent-router
- messaging
- swarm
---
"""
# 🌉 BOS Agent Router 桥接器 (BOS Agent Router Bridge)
# 职责: 桥接 MCP BOS Agent Router 服务器，提供 Agent 间消息路由功能及群体网络注册与发现

import asyncio
import json
import logging
import os
import sqlite3
import time
import uuid
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)
BOS_ROOT = os.environ.get("BOS_ROOT") or str(ProjectPaths.root())
DB_PATH = os.environ.get("BOS_ROUTER_DB", str(ProjectPaths.get_core_db_path("messages.db")))


def _connect() -> sqlite3.Connection:
    """Return a managed SQLite connection for the bridge database."""
    return managed_connection(sqlite3.connect(DB_PATH))


def _create_schema(conn: sqlite3.Connection) -> None:
    """Create required tables on an open connection."""
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            source TEXT,
            target TEXT,
            phase INTEGER,
            summary TEXT,
            content TEXT,
            constraints TEXT,
            status TEXT,
            created_at REAL,
            type TEXT DEFAULT 'COMMAND',
            payload TEXT,
            context_hash TEXT,
            eu_budget REAL DEFAULT 0.0,
            ttl INTEGER DEFAULT 0
        )
    """
    )
    try:
        cursor.execute("ALTER TABLE messages ADD COLUMN type TEXT DEFAULT 'COMMAND'")
        cursor.execute("ALTER TABLE messages ADD COLUMN payload TEXT")
        cursor.execute("ALTER TABLE messages ADD COLUMN context_hash TEXT")
        cursor.execute("ALTER TABLE messages ADD COLUMN eu_budget REAL DEFAULT 0.0")
        cursor.execute("ALTER TABLE messages ADD COLUMN ttl INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS nodes (
            id TEXT PRIMARY KEY,
            role TEXT,
            node_type TEXT,
            status TEXT,
            last_heartbeat REAL
        )
    """
    )


def _ensure_db() -> None:
    """Ensure the DB and required tables exist, auto-recovering from corruption."""
    import shutil  # noqa: PLC0415
    import time  # noqa: PLC0415

    try:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        with _connect() as conn:
            _create_schema(conn)
    except sqlite3.DatabaseError:
        # Corrupt DB: back it up and recreate from scratch.
        if DB_PATH != ":memory:" and os.path.exists(DB_PATH):
            backup = f"{DB_PATH}.corrupt.{int(time.time())}"
            try:
                shutil.move(DB_PATH, backup)
                _log.warning("⚠️ [Bridge] Corrupt DB backed up to %s, recreating.", backup)
            except OSError:
                try:
                    os.unlink(DB_PATH)
                except OSError:
                    pass
        try:
            with _connect() as conn:
                _create_schema(conn)
        except (sqlite3.Error, OSError) as retry_exc:
            _log.warning("⚠️ [Bridge] Failed to recreate DB at %s: %s", DB_PATH, retry_exc)
    except (sqlite3.Error, OSError) as exc:
        _log.info("⚠️ [Bridge] Failed to initialize MCP DB at %s: %s", DB_PATH, exc)


# Initialize DB on load
_ensure_db()


def agent_receive(target: str) -> list[dict[str, Any]]:
    """从 SQLite 读取发给 target 的 pending 消息"""
    messages = []
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, source, content, phase, summary FROM messages WHERE target=? AND status IN ('pending', 'read')",
                (target,),
            )
            rows = cursor.fetchall()
            for r in rows:
                msg = {"id": r[0], "source": r[1], "content": r[2], "phase": r[3], "summary": r[4]}
                try:
                    msg["content"] = json.loads(r[2]) if r[2] is not None else {}
                except (
                    json.JSONDecodeError,
                    ValueError,
                    TypeError,
                ) as exc:  # non-JSON message content
                    _log.warning("message content JSON decode failed: %s", exc)
                messages.append(msg)
                cursor.execute("UPDATE messages SET status='read' WHERE id=?", (r[0],))
    except (json.JSONDecodeError, ValueError, sqlite3.Error, KeyError, AttributeError) as exc:
        _log.info("[Bridge Error] %s", exc)

    return messages


def agent_ack(msg_id: str) -> bool:
    """将消息标记为 processed"""
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE messages SET status='processed' WHERE id=?", (msg_id,))
        return True
    except sqlite3.Error as exc:
        _log.info("[Bridge Error] %s", exc)
        return False


def agent_send(
    source: str,
    target: str,
    phase: int,
    summary: str,
    content: Any,
    constraints: str = "",
) -> str | None:
    """发送消息"""
    msg_id = str(uuid.uuid4())
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            content_str = json.dumps(content) if isinstance(content, dict) else str(content)
            cursor.execute(
                "INSERT INTO messages (id, source, target, phase, summary, content, constraints, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    msg_id,
                    source,
                    target,
                    phase,
                    summary,
                    content_str,
                    constraints,
                    "pending",
                    time.time(),
                ),
            )
        return msg_id
    except (json.JSONDecodeError, ValueError, sqlite3.Error) as exc:
        _log.info("[Bridge Error] %s", exc)
        return None


def agent_send_envelope(envelope: Any) -> str | None:
    """Send a MessageEnvelope with persistent rate limiting."""
    import time

    # Rate-limit check via nucleus-internal DI registry (TD-023 / Wave 22).
    # organs.D_Immunity wires the concrete limiter at startup via
    # register_rate_limiter(); if wiring is unavailable we fail closed so
    # protective control is never silently bypassed.
    try:
        from nucleus.Z_Spore.interfaces.rate_limiter import (
            get_registered_rate_limiter,  # noqa: PLC0415
        )

        limiter = get_registered_rate_limiter()
        if limiter is None:
            _log.warning(
                "⚠️ [Rate Limiter] No registered limiter for envelope %s; rejecting send.",
                getattr(envelope, "id", "<unknown>"),
            )
            return None

        allowed, info = limiter.check_limit(
            source=envelope.source,
            target=envelope.target,
            eu_budget=envelope.eu_budget,
        )
        if not allowed:
            _log.info(
                "🚫 [Rate Limit] Source '%s' rate limited. Reason: %s. Retry after: %ss",
                envelope.source,
                info["reason"],
                info.get("retry_after", 60),
            )
            return None
    except ImportError as exc:
        _log.warning("⚠️ [Rate Limiter] Import unavailable; rejecting send: %s", exc)
        return None
    except Exception as exc:  # noqa: BLE001
        _log.warning("⚠️ [Rate Limiter] Check failed; rejecting send: %s", exc)
        return None

    try:
        with _connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            cursor = conn.cursor()
            payload_str = (
                json.dumps(envelope.payload)
                if isinstance(envelope.payload, dict)
                else str(envelope.payload)
            )
            cursor.execute(
                """
                INSERT INTO messages
                (id, source, target, type, payload, context_hash, eu_budget, ttl, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    envelope.id,
                    envelope.source,
                    envelope.target,
                    envelope.type,
                    payload_str,
                    envelope.context_hash,
                    envelope.eu_budget,
                    envelope.ttl,
                    "pending",
                    time.time(),
                ),
            )
        return envelope.id
    except sqlite3.OperationalError as exc:
        _log.info("⚠️ [Bridge Error] Database locked or unavailable: %s", exc)
        return None
    except (json.JSONDecodeError, ValueError, sqlite3.Error) as exc:
        _log.info("[Bridge Error] %s", exc)
        return None


def agent_receive_envelopes(target: str) -> list[Any]:
    """Receive pending MessageEnvelopes for target"""
    from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

    envelopes = []
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, source, target, type, payload, context_hash, eu_budget, ttl FROM messages WHERE target=? AND status IN ('pending', 'read')",
                (target,),
            )
            rows = cursor.fetchall()
            for r in rows:
                payload = {}
                try:
                    if r[4]:
                        payload = json.loads(r[4])
                except (json.JSONDecodeError, ValueError) as exc:  # non-JSON message payload
                    _log.warning("message payload JSON decode failed: %s", exc)
                env = MessageEnvelope(
                    id=r[0],
                    source=r[1],
                    target=r[2],
                    type=r[3] or "COMMAND",
                    payload=payload,
                    context_hash=r[5] or "",
                    eu_budget=r[6] or 0.0,
                    ttl=r[7] or 0,
                )
                envelopes.append(env)
                cursor.execute("UPDATE messages SET status='read' WHERE id=?", (r[0],))
    except (json.JSONDecodeError, ValueError, sqlite3.Error) as exc:
        _log.info("[Bridge Error] %s", exc)
    return envelopes


# ==========================================
# Swarm Mode Extensions (Discovery & Registry)
# ==========================================


def register_node(node_id: str, role: str, node_type: str = "passive") -> bool:
    """
    注册当前进程为一个 Swarm 节点（主动 Agent 或被动 Worker）
    node_type: 'passive' (后台守护拉起) 或 'active' (主动附身如OpenCode)
    """
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            now = time.time()
            cursor.execute(
                """
                INSERT INTO nodes (id, role, node_type, status, last_heartbeat)
                VALUES (?, ?, ?, 'online', ?)
                ON CONFLICT(id) DO UPDATE SET
                    role=excluded.role,
                    node_type=excluded.node_type,
                    status='online',
                    last_heartbeat=excluded.last_heartbeat
                """,
                (node_id, role, node_type, now),
            )
        return True
    except sqlite3.Error as exc:
        _log.info("[Registry Error] %s", exc)
        return False


def heartbeat(node_id: str) -> None:
    """更新节点的心跳时间"""
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE nodes SET last_heartbeat=?, status='online' WHERE id=?",
                (time.time(), node_id),
            )
    except sqlite3.Error as e:
        _log.warning("node heartbeat update failed: %s", e)


def get_online_nodes(timeout_seconds: int = 30) -> list[dict[str, Any]]:
    """查询当前活跃的节点 (30秒内有心跳的)"""
    active_nodes = []
    try:
        with _connect() as conn:
            cursor = conn.cursor()
            cutoff = time.time() - timeout_seconds
            cursor.execute(
                "SELECT id, role, node_type, status FROM nodes WHERE last_heartbeat > ?",
                (cutoff,),
            )
            rows = cursor.fetchall()
            for r in rows:
                active_nodes.append({"id": r[0], "role": r[1], "type": r[2], "status": r[3]})
    except sqlite3.Error as e:
        _log.info(f"[Registry Error] {e}")
    return active_nodes


def run_epilogue(worker_id: str, lessons_learned: str) -> bool:
    """Epilogue phase: store lessons learned to FactGraph after task completion."""
    _log.info(f"Running epilogue for worker {worker_id}")
    uri = f"bos://memory/workspace/{worker_id}/epilogue"
    payload = {
        "worker_id": worker_id,
        "lessons_learned": lessons_learned,
        "recorded_at": time.time(),
    }
    params = {
        "action": "write",
        "key": uri,
        "value": json.dumps(payload),
        "consolidate": True,
    }
    try:
        from nucleus.Z_Microkernel.organs.uri_router import Router

        result = asyncio.run(Router.call(uri, params))
    except (subprocess.SubprocessError, OSError, ImportError) as exc:
        _log.warning("Epilogue failed for %s: %s", worker_id, exc)
        return False

    return not isinstance(result, dict) or result.get("status") in {"ok", "success"}
