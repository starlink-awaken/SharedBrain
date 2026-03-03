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

import json
import os
import sqlite3
import time
import uuid
from pathlib import Path

# Use BOS_ROOT environment variable if available, otherwise assume we are in nucleus/Z-Microkernel/organs
BOS_ROOT = os.environ.get("BOS_ROOT")
if not BOS_ROOT:
    # Fallback: resolve from current file location
    # current: nucleus/Z-Microkernel/organs/bos_agent_router_bridge.py
    # root: ../../../
    BOS_ROOT = str(Path(__file__).parent.parent.parent.parent.resolve())

# CONFIG: Load paths from environment or default to standard locations
# This allows overriding the data directory for testing or different deployments
DATA_DIR = os.environ.get("BOS_DATA_DIR", os.path.join(BOS_ROOT, "organs", "D-Execution", "data"))
BRIDGE_DATA_DIR = os.path.join(DATA_DIR, "bos_mcp")
DB_PATH = os.environ.get("BOS_ROUTER_DB", os.path.join(BRIDGE_DATA_DIR, "messages.db"))


def _ensure_db():
    """Ensure the DB and required tables exist"""
    try:
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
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
                created_at REAL
            )
        """
        )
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
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"⚠️ [Bridge] Failed to initialize MCP DB at {DB_PATH}: {e}")


# Initialize DB on load
_ensure_db()


def agent_receive(target):
    """从 SQLite 读取发给 target 的 pending 消息"""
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
            except Exception:
                pass
            messages.append(msg)
            cursor.execute("UPDATE messages SET status='read' WHERE id=?", (r[0],))

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[Bridge Error] {e}")

    return messages


def agent_ack(msg_id):
    """将消息标记为 processed"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE messages SET status='processed' WHERE id=?", (msg_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[Bridge Error] {e}")
        return False


def agent_send(source, target, phase, summary, content, constraints=""):
    """发送消息"""
    msg_id = str(uuid.uuid4())
    try:
        conn = sqlite3.connect(DB_PATH)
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
        conn.commit()
        conn.close()
        return msg_id
    except Exception as e:
        print(f"[Bridge Error] {e}")
        return None


# ==========================================
# Swarm Mode Extensions (Discovery & Registry)
# ==========================================


def register_node(node_id, role, node_type="passive"):
    """
    注册当前进程为一个 Swarm 节点（主动 Agent 或被动 Worker）
    node_type: 'passive' (后台守护拉起) 或 'active' (主动附身如OpenCode)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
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
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[Registry Error] {e}")
        return False


def heartbeat(node_id):
    """更新节点的心跳时间"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE nodes SET last_heartbeat=?, status='online' WHERE id=?", (time.time(), node_id)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_online_nodes(timeout_seconds=30):
    """查询当前活跃的节点 (30秒内有心跳的)"""
    active_nodes = []
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cutoff = time.time() - timeout_seconds
        cursor.execute(
            "SELECT id, role, node_type, status FROM nodes WHERE last_heartbeat > ?", (cutoff,)
        )
        rows = cursor.fetchall()
        for r in rows:
            active_nodes.append({"id": r[0], "role": r[1], "type": r[2], "status": r[3]})
        conn.close()
    except Exception as e:
        print(f"[Registry Error] {e}")
    return active_nodes
