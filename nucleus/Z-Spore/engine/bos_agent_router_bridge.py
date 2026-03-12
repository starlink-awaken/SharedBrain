from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Bridge
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L2
Constraint: "[!!] BOS_AGENT_ROUTER_BRIDGE"
Summary: 'BOS Agent Router 桥接器 - 连接 MCP BOS Agent Router 服务器，实现 Agent 间消息路由'
Tags:
- bridge
- mcp
- agent-router
- messaging
---
"""
# 🌉 BOS Agent Router 桥接器 (BOS Agent Router Bridge)
# 职责: 桥接 MCP BOS Agent Router 服务器，提供 Agent 间消息路由功能

import json
import logging
import os
import sqlite3
import time
import uuid

_log = logging.getLogger(__name__)
DB_PATH = os.path.expanduser("~/.bos-mcp/messages.db")



DB_PATH = os.path.expanduser("~/.bos-mcp/messages.db")


def agent_receive(target):
    """从 SQLite 模拟读取发给 target 的 pending 消息"""
    if not os.path.exists(DB_PATH):
        return []

    messages = []
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, source, content, phase, summary FROM messages WHERE target=? AND status IN ('pending', 'read')",
            (target,),
        )
        rows = cursor.fetchall()
        for r in rows:
            msg = {"id": r[0], "source": r[1], "content": r[2], "phase": r[3], "summary": r[4]}
            try:
                msg["content"] = json.loads(r[2])
            except Exception as e:
                _log.warning("message content JSON decode failed: %s", e)
            messages.append(msg)
            cursor.execute("UPDATE messages SET status='read' WHERE id=?", (r[0],))

        conn.commit()
        conn.close()
    except Exception:
        _log.info("[Bridge Error] {e}")

    return messages


def agent_ack(msg_id):
    """将消息标记为 processed"""
    if not os.path.exists(DB_PATH):
        return False

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE messages SET status='processed' WHERE id=?", (msg_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        _log.info("[Bridge Error] {e}")
        return False


def agent_send(source, target, phase, summary, content, constraints=""):
    """模拟发送消息"""
    msg_id = str(uuid.uuid4())
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (id, source, target, phase, summary, content, constraints, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                msg_id,
                source,
                target,
                phase,
                summary,
                json.dumps(content) if isinstance(content, dict) else str(content),
                constraints,
                "pending",
                time.time(),
            ),
        )
        conn.commit()
        conn.close()
        return msg_id
    except Exception:
        _log.info("[Bridge Error] {e}")
        return None


def agent_send_envelope(envelope) -> str | None:
    """Send a MessageEnvelope through the BOS Agent Router.

    Accepts any object with .source, .target, .type, .payload attributes
    (compatible with nucleus.interfaces.synapse.MessageEnvelope).
    Returns the message ID string on success, None on failure.
    """
    # Rate-limit check via nucleus-internal DI registry (TD-023 / Wave 22).
    # organs.D_Immunity wires the concrete limiter at startup via
    # register_rate_limiter(); if not yet wired we fail-open (no import violation).
    try:
        from nucleus.interfaces.rate_limiter import get_registered_rate_limiter  # noqa: PLC0415

        limiter = get_registered_rate_limiter()
        if limiter is not None:
            allowed, info = limiter.check_limit(
                source=envelope.source,
                target=envelope.target,
                eu_budget=getattr(envelope, "eu_budget", 1.0),
            )
            if not allowed:
                _log.warning(
                    "🚫 [Rate Limit] %s → %s blocked. Reason: %s",
                    envelope.source,
                    envelope.target,
                    info.get("reason"),
                )
                return None
    except Exception as exc:
        _log.debug("⚠️ [Rate Limiter] Error (fail-open): %s", exc)

    source = getattr(envelope, "source", "unknown")
    target = getattr(envelope, "target", "unknown")
    phase = getattr(envelope, "type", "COMMAND")
    payload = getattr(envelope, "payload", {})
    summary = str(payload) if payload else ""
    content = payload if isinstance(payload, dict) else {"data": str(payload)}
    return agent_send(
        source=source,
        target=target,
        phase=phase,
        summary=summary,
        content=content,
    )
