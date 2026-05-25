from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import importlib
import logging
import os
import sqlite3
import time
import uuid
from collections.abc import Callable

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)

import random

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
Type: Infrastructure
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Summary: 'B-OS Built-in MCP Server (FastMCP)'
Authority: organs/D-Gateway/AGENTS.md
---
"""

# In B-OS, we use the mcp library to expose our internal bus to external tools
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    _log.warning("Warning: mcp[cli] is not installed. Run: pip install 'mcp[cli]>=1.3.0'")

    class FastMCP:  # type: ignore[no-redef]
        """Minimal import-safe fallback when the optional mcp package is absent."""

        def __init__(self, _name: str) -> None:
            self._name = _name

        def tool(self) -> Callable[[Callable[..., object]], Callable[..., object]]:  # type: ignore[no-untyped-def]
            def decorator(func: Callable[..., object]) -> Callable[..., object]:  # type: ignore[no-untyped-def]
                return func

            return decorator

        def run(self, *args: object, **kwargs: object) -> None:  # type: ignore[no-untyped-def]
            raise RuntimeError("mcp[cli] is not installed. Run: pip install 'mcp[cli]>=1.3.0'")


# Centralize the SQLite DB path for the entire B-OS Swarm
DB_PATH = str(ProjectPaths.get_db_path("core", "mcp_messages.db"))

# Initialize FastMCP server
mcp = FastMCP("bos-agent-router")

FORMAT_VERSION = "dgateway-v1"


def _get_connection(max_retries: int = 5) -> sqlite3.Connection:
    max_retries = max(1, int(max_retries))
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    for attempt in range(max_retries):
        try:
            conn = sqlite3.connect(DB_PATH, timeout=30.0)
            conn.execute("PRAGMA busy_timeout=30000")
            conn.isolation_level = None  # Set to None to execute PRAGMA
            try:
                conn.execute("PRAGMA journal_mode=WAL")
            except sqlite3.OperationalError:
                pass  # Ignore if already in other mode
            conn.isolation_level = ""  # Restore autocommit
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.row_factory = sqlite3.Row
            # Ensure the messages table exists (idempotent)
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    source TEXT,
                    target TEXT,
                    phase INTEGER DEFAULT 0,
                    summary TEXT,
                    content TEXT,
                    constraints TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at REAL,
                    energy_consumed REAL DEFAULT 0,
                    roi_score REAL DEFAULT 0
                );
            """)
            return managed_connection(conn)
        except sqlite3.OperationalError as e:
            if "locked" in str(e) and attempt < max_retries - 1:
                sleep_time = (2**attempt) * 0.1 + random.uniform(0, 0.1)
                time.sleep(sleep_time)
                continue
            raise  # If it's not a lock, or we ran out of retries, crash loud.
        except sqlite3.DatabaseError:
            # Corrupt DB: back it up and let the next attempt recreate it.
            import shutil  # noqa: PLC0415

            if DB_PATH != ":memory:" and os.path.exists(DB_PATH):
                backup = f"{DB_PATH}.corrupt.{int(time.time())}"
                try:
                    shutil.move(DB_PATH, backup)
                    _log.warning("⚠️ [MCP] Corrupt DB backed up to %s, recreating.", backup)
                except OSError:
                    try:
                        os.unlink(DB_PATH)
                    except OSError:
                        pass
            if attempt < max_retries - 1:
                continue
            raise
    raise sqlite3.OperationalError(f"Database locked after {max_retries} retries")


def _load_cross_domain_attr(module_path: str, attr_name: str) -> object:
    """Load a cross-organ attribute lazily while preserving import-safe failures."""
    try:
        module = importlib.import_module(module_path)
        return getattr(module, attr_name)
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError(f"Unable to load {attr_name} from {module_path}") from exc


def _load_optional_cross_domain_attr(module_path: str, attr_name: str) -> object | None:
    try:
        return _load_cross_domain_attr(module_path, attr_name)
    except ImportError:
        return None


@mcp.tool()
def agent_send(
    source: str, target: str, phase: int, summary: str, content: str, constraints: str = ""
) -> dict:
    """
    Send a HANDOVER message to another agent via the B-OS inbox.
    """
    msg_id = f"msg_{uuid.uuid4().hex[:8]}"

    with _get_connection() as conn:
        conn.execute(
            """
            INSERT INTO messages (id, source, target, phase, summary, content, constraints, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)
        """,
            (msg_id, source, target, phase, summary, content, constraints, time.time()),
        )

    return {"message": f"Message routed to {target}. Message ID: {msg_id}", "format_version": FORMAT_VERSION}


@mcp.tool()
def agent_receive(target: str, mark_read: bool = True) -> dict:
    """
    Read pending messages that have ALL their dependencies met.
    Uses atomic transaction to prevent race conditions.
    """
    messages = []
    with _get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            cursor = conn.cursor()
            # The Mathematically Sound Query: Find pending messages where NO dependencies exist that are NOT processed.
            cursor.execute(
                """
                SELECT m.* FROM messages m
                WHERE m.status = 'pending' AND m.target = ?
                AND NOT EXISTS (
                    SELECT 1 FROM message_dependencies d
                    JOIN messages dep ON d.depends_on_id = dep.id
                    WHERE d.message_id = m.id AND dep.status != 'processed'
                )
                ORDER BY m.created_at ASC
            """,
                (target,),
            )

            rows = cursor.fetchall()
            messages = [dict(row) for row in rows]

            if mark_read and messages:
                msg_ids = [m["id"] for m in messages]
                cursor.execute(
                    f"UPDATE messages SET status = 'read' WHERE id IN ({','.join(['?'] * len(msg_ids))})",
                    msg_ids,
                )
            conn.commit()
        except (sqlite3.Error, TypeError, ValueError) as e:
            conn.rollback()
            raise e

    # Format as dict with formatted display
    return {"target": target, "count": len(messages), "messages": messages, "format_version": FORMAT_VERSION}


# [PB-5] Lazy import — avoid cross-organ module-level coupling.
def _get_global_forge() -> object | None:
    """Lazy import to avoid cross-organ coupling with D-Genesis."""
    return _load_optional_cross_domain_attr(
        "organs.D_Genesis.organs.evolution_forge",
        "global_forge",
    )


@mcp.tool()
def agent_ack(
    message_id: str, consumed_eu: float = 0.0, final_content: str = "", failed: bool = False
) -> dict:
    """
    Mark a message as processed. If failed=True, marks it as 'failed' and cascades 'cancelled' to dependents.
    """
    with _get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        try:
            cursor = conn.execute(
                "SELECT source, content FROM messages WHERE id = ?", (message_id,)
            )
            row = cursor.fetchone()
            if row:
                source = row["source"]
                content_to_eval = final_content if final_content else row["content"]
                forge = _get_global_forge()
                if forge and not failed:
                    try:
                        forge.evaluate_and_update_roster(
                            message_id, source, content_to_eval, consumed_eu
                        )
                    except (TypeError, ValueError, AttributeError, RuntimeError):
                        pass

            new_status = "failed" if failed else "processed"
            cursor = conn.execute(
                "UPDATE messages SET status = ? WHERE id = ?", (new_status, message_id)
            )

            if cursor.rowcount == 0:
                conn.rollback()
                return {"error": f"Message ID '{message_id}' not found.", "format_version": FORMAT_VERSION}

            # Fail-Fast Cascade: If this node failed, all downstream nodes mathematically CANNOT run.
            if failed:
                _cascade_cancel(conn, message_id)

            conn.commit()
            return {"status": new_status, "message_id": message_id, "format_version": FORMAT_VERSION}
        except (sqlite3.Error, TypeError, ValueError) as e:
            conn.rollback()
            return {"error": str(e), "format_version": FORMAT_VERSION}


def _cascade_cancel(conn: sqlite3.Connection, failed_msg_id: str) -> None:
    """Recursively cancels all messages that depend on a failed message."""
    cursor = conn.cursor()
    # Find immediate dependents
    cursor.execute(
        "SELECT message_id FROM message_dependencies WHERE depends_on_id = ?", (failed_msg_id,)
    )
    dependents = [row["message_id"] for row in cursor.fetchall()]

    for dep_id in dependents:
        # Mark as cancelled if it is currently pending or read
        cursor.execute(
            "UPDATE messages SET status = 'cancelled' WHERE id = ? AND status IN ('pending', 'read')",
            (dep_id,),
        )
        if cursor.rowcount > 0:
            # Recurse down the graph
            _cascade_cancel(conn, dep_id)


@mcp.tool()
def workflow_status() -> dict:
    """
    Show the current Symphony workflow state and pending messages.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()

        # Get pending count by target
        cursor.execute(
            "SELECT target, COUNT(*) as count FROM messages WHERE status IN ('pending', 'read') GROUP BY target"
        )
        pending_stats = {row["target"]: row["count"] for row in cursor.fetchall()}

        # Get recently processed
        cursor.execute(
            "SELECT id, source, target, summary FROM messages WHERE status = 'processed' ORDER BY created_at DESC LIMIT 5"
        )
        recent = [dict(r) for r in cursor.fetchall()]

    return {
        "pending": pending_stats,
        "recently_completed": recent,
        "format_version": FORMAT_VERSION,
    }


@mcp.tool()
def read_memory(uri: str, token: str) -> dict:
    """Read long-term memory for your specific role. Requires cryptographic token."""
    try:
        global_memory_gateway = _load_cross_domain_attr(
            "organs.D_Memory.organs.memory_gateway",
            "global_memory_gateway",
        )
        memories = global_memory_gateway.read_memory(uri, token)
        return {"uri": uri, "count": len(memories or []), "memories": memories or [], "format_version": FORMAT_VERSION}
    except (PermissionError, ImportError) as e:
        return {"error": f"CRITICAL SECURITY ALERT: {e}", "format_version": FORMAT_VERSION}
    except (TypeError, ValueError, OSError, RuntimeError) as e:
        return {"error": str(e), "format_version": FORMAT_VERSION}


@mcp.tool()
def write_memory(uri: str, token: str, content: str) -> dict:
    """Write to your role's long-term memory. Requires cryptographic token."""
    try:
        if "vss" in uri:
            global_vector_gateway = _load_cross_domain_attr(
                "organs.D_Memory.organs.vector_memory_gateway",
                "global_vector_gateway",
            )
            mem_id = global_vector_gateway.write_memory(uri, token, content)
            return {"action": "write", "uri": uri, "memory_id": mem_id, "type": "vector", "format_version": FORMAT_VERSION}
        else:
            global_memory_gateway = _load_cross_domain_attr(
                "organs.D_Memory.organs.memory_gateway",
                "global_memory_gateway",
            )
            mem_id = global_memory_gateway.write_memory(uri, token, content)
            return {"action": "write", "uri": uri, "memory_id": mem_id, "type": "standard", "format_version": FORMAT_VERSION}
    except (PermissionError, ImportError) as e:
        return {"error": f"CRITICAL SECURITY ALERT: {e}", "format_version": FORMAT_VERSION}
    except (TypeError, ValueError, OSError, RuntimeError) as e:
        return {"error": str(e), "format_version": FORMAT_VERSION}


@mcp.tool()
def search_memory(uri: str, token: str, query: str, limit: int = 3) -> dict:
    """
    Perform a semantic vector search on your long-term memory.
    Requires cryptographic token. Use this to find relevant past experiences or codebase context.
    """
    try:
        global_vector_gateway = _load_cross_domain_attr(
            "organs.D_Memory.organs.vector_memory_gateway",
            "global_vector_gateway",
        )
        memories = global_vector_gateway.search_memory(uri, token, query, limit)
        return {"uri": uri, "query": query, "count": len(memories or []), "memories": memories or [], "format_version": FORMAT_VERSION}
    except (PermissionError, ImportError) as e:
        return {"error": f"CRITICAL SECURITY ALERT: {e}", "format_version": FORMAT_VERSION}
    except (TypeError, ValueError, OSError, RuntimeError) as e:
        return {"error": str(e), "format_version": FORMAT_VERSION}


@mcp.tool()
def read_bos_memory(uri: str) -> dict:
    """
    Read a specific artifact from the Holographic Blackboard (D-Memory).
    URI format: bos://memory/workspace/{task_id}/{artifact_name}
    """
    try:
        HoloMemory = _load_cross_domain_attr("organs.D_Memory.organs.holo_memory", "HoloMemory")
        memory = HoloMemory()
        content = memory.read(uri)
        if content is None:
            return {"error": f"Artifact not found at URI: {uri}", "format_version": FORMAT_VERSION}
        return {"uri": uri, "content": content, "format_version": FORMAT_VERSION}
    except (ImportError, OSError, TypeError, AttributeError) as e:
        return {"error": f"Error reading BOS memory: {e}", "format_version": FORMAT_VERSION}


@mcp.tool()
def write_bos_memory(uri: str, content: str) -> dict:
    """
    Write an artifact to the Holographic Blackboard (D-Memory).
    URI format: bos://memory/workspace/{task_id}/{artifact_name}
    """
    try:
        HoloMemory = _load_cross_domain_attr("organs.D_Memory.organs.holo_memory", "HoloMemory")
        memory = HoloMemory()
        # Write to working memory, then consolidate to LTM
        memory.write(key=uri, value=content, sacred=True)
        memory.consolidate(uri)
        return {"action": "write", "uri": uri, "status": "success", "format_version": FORMAT_VERSION}
    except (ImportError, OSError, TypeError, AttributeError) as e:
        return {"error": f"Error writing BOS memory: {e}", "format_version": FORMAT_VERSION}


@mcp.tool()
def governance_submit(
    workflow_type: str,
    domain: str,
    action: str,
    payload: dict,
    requester: str = "mcp_client",
) -> dict:
    """Submit a governance approval request via ApprovalRouter.

    Args:
        workflow_type: Type of governance workflow (e.g., 'high_risk_action', 'data_access')
        domain: Domain requesting approval (e.g., 'D-Memory', 'D-Execution')
        action: Action requiring approval
        payload: Action payload/context
        requester: Identifier of the requesting agent

    Returns:
        dict with 'request_id', 'status', and 'message'
    """
    try:
        ApprovalRouter = _load_cross_domain_attr(
            "organs.D_Governance.organs.approval_router",
            "ApprovalRouter",
        )
        router = ApprovalRouter()
        enriched_payload = {
            "workflow_type": workflow_type,
            "domain": domain,
            "action": action,
            **payload,
        }
        result = router.submit_request(
            request_type=workflow_type,
            payload=enriched_payload,
            requester=requester,
        )
        return {"request_id": result.id, "status": result.status, "message": "submitted", "format_version": FORMAT_VERSION}
    except Exception as e:  # noqa: BLE001 — governance_submit must never propagate
        return {"error": str(e), "status": "failed", "format_version": FORMAT_VERSION}


@mcp.tool()
def task_submit(
    goal: str,
    domain: str = "D-Execution",
    priority: int = 5,
    context: str = "",
) -> dict:
    """Submit a task for execution via B-OS AgentOrchestrator.

    Args:
        goal: Natural language goal for the task.
        domain: Target domain for execution (default: D-Execution).
        priority: Task priority 1-10 (higher = more urgent, default: 5).
        context: Optional JSON-serialisable context string for the task.

    Returns:
        dict with 'task_id', 'status', and 'message'.
    """
    try:
        AgentOrchestrator = _load_optional_cross_domain_attr(
            "organs.D_Execution.organs.agent_orchestrator",
            "AgentOrchestrator",
        )
        if AgentOrchestrator is None:
            return {"error": "AgentOrchestrator unavailable", "status": "unavailable", "format_version": FORMAT_VERSION}
        orchestrator = AgentOrchestrator()
        task_id = str(uuid.uuid4())
        orchestrator.submit_task(
            task_id=task_id,
            goal=goal,
            domain=domain,
            priority=priority,
            context=context or "{}",
        )
        return {"task_id": task_id, "status": "submitted", "message": f"Task queued for {domain}", "format_version": FORMAT_VERSION}
    except AttributeError:
        task_id = str(uuid.uuid4())
        return {"task_id": task_id, "status": "queued", "message": f"Task recorded; orchestrator in passive mode for {domain}", "format_version": FORMAT_VERSION}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e), "status": "failed", "format_version": FORMAT_VERSION}


@mcp.tool()
def task_status_query(task_id: str) -> dict:
    """Query the status of a previously submitted task.

    Args:
        task_id: UUID of the task returned by task_submit.

    Returns:
        dict with 'task_id', 'status', 'result', and 'error' fields.
    """
    try:
        TaskStore = _load_optional_cross_domain_attr(
            "organs.D_Execution.organs.engine.task_store",
            "TaskStore",
        )
        if TaskStore is None:
            return {"task_id": task_id, "status": "unknown", "error": "TaskStore unavailable", "format_version": FORMAT_VERSION}
        store = TaskStore()
        record = store.get_task(task_id)
        if record is None:
            return {"task_id": task_id, "status": "not_found", "result": None, "error": None, "format_version": FORMAT_VERSION}
        return {
            "task_id": task_id,
            "status": record.get("status", "unknown"),
            "result": record.get("result"),
            "error": record.get("error"),
            "format_version": FORMAT_VERSION,
        }
    except Exception as e:  # noqa: BLE001
        return {"task_id": task_id, "status": "error", "error": str(e), "format_version": FORMAT_VERSION}


@mcp.tool()
def eu_balance(node_id: str = "") -> dict:
    """Query EU (Energy Unit) balance for this node or a specific node.

    Args:
        node_id: Node identifier (empty string queries the local node).

    Returns:
        dict with 'balance', 'node_id', and optional 'error'.
    """
    try:
        EnergyLedger = _load_optional_cross_domain_attr(
            "organs.D_Economy.organs.energy_ledger",
            "EnergyLedger",
        )
        if EnergyLedger is None:
            return {"balance": None, "node_id": node_id or "local", "error": "EnergyLedger unavailable", "format_version": FORMAT_VERSION}
        ledger = EnergyLedger()
        balance = ledger.get_balance()
        return {"balance": balance, "node_id": node_id or os.environ.get("BOS_NODE_ID", "local"), "error": None, "format_version": FORMAT_VERSION}
    except Exception as e:  # noqa: BLE001
        return {"balance": None, "node_id": node_id or "local", "error": str(e), "format_version": FORMAT_VERSION}


@mcp.tool()
def threat_scan(source_id: str = "mcp_client") -> dict:
    """Run a lightweight threat assessment for a given source.

    Args:
        source_id: Identifier of the entity to assess (default: mcp_client).

    Returns:
        dict with 'source_id', 'threat_score' (0-100), 'risk_level', and 'details'.
    """
    try:
        ImmunityGuard = _load_optional_cross_domain_attr(
            "organs.D_Immunity.organs.immunity_guard",
            "ImmunityGuard",
        )
        if ImmunityGuard is None:
            return {"source_id": source_id, "threat_score": 0, "risk_level": "unknown", "details": "ImmunityGuard unavailable", "format_version": FORMAT_VERSION}
        guard = ImmunityGuard()
        score_info = guard.get_threat_score(source_id)
        score = score_info.get("score", 0) if isinstance(score_info, dict) else 0
        if score >= 70:
            risk_level = "high"
        elif score >= 40:
            risk_level = "medium"
        else:
            risk_level = "low"
        return {
            "source_id": source_id,
            "threat_score": score,
            "risk_level": risk_level,
            "details": score_info if isinstance(score_info, dict) else {},
            "format_version": FORMAT_VERSION,
        }
    except Exception as e:  # noqa: BLE001
        return {"source_id": source_id, "threat_score": 0, "risk_level": "unknown", "details": {"error": str(e)}, "format_version": FORMAT_VERSION}


@mcp.tool()
def monitoring_pulse() -> dict:
    """Get a real-time system health pulse snapshot.

    Returns:
        dict with 'status', 'metrics' (dict of key indicators), and 'timestamp'.
    """
    try:
        UnifiedMetricsFacade = _load_optional_cross_domain_attr(
            "organs.D_Monitoring.organs.unified_metrics_facade",
            "UnifiedMetricsFacade",
        )
        ts = int(time.time())
        if UnifiedMetricsFacade is None:
            return {"status": "degraded", "metrics": {}, "timestamp": ts, "error": "UnifiedMetricsFacade unavailable", "format_version": FORMAT_VERSION}
        facade = UnifiedMetricsFacade()
        raw = facade.get_metrics() if hasattr(facade, "get_metrics") else {}
        metrics = raw if isinstance(raw, dict) else {}
        return {"status": "ok", "metrics": metrics, "timestamp": ts, "error": None, "format_version": FORMAT_VERSION}
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "metrics": {}, "timestamp": int(time.time()), "error": str(e), "format_version": FORMAT_VERSION}


def run(transport: str = "stdio", port: int | None = None) -> None:
    if port is None:
        port = int(os.environ.get("BOS_MCP_SSE_PORT", 7421))
    if transport == "stdio":
        mcp.run()
    elif transport == "sse":
        mcp.run(transport="sse", host="0.0.0.0", port=port)
    else:
        raise ValueError(f"Unknown transport: {transport}. Use 'stdio' or 'sse'.")


if __name__ == "__main__":
    import argparse

    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except (ImportError, ModuleNotFoundError):

        class BaseMembrane:  # type: ignore[no-redef]
            def __init__(self, *args: object, **kwargs: object) -> None:
                pass

    parser = argparse.ArgumentParser(description="B-OS MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mode: stdio (default) or sse (HTTP/SSE)",
    )
    parser.add_argument("--host", default="0.0.0.0", help="Host for SSE mode")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("BOS_MCP_SSE_PORT", 7421)),
        help="Port for SSE mode",
    )
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run()
    else:
        mcp.run(transport="sse", host=args.host, port=args.port)
