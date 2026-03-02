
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
---
"""
import os
import sqlite3
import time
import uuid

# In B-OS, we use the mcp library to expose our internal bus to external tools
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("Warning: mcp[cli] is not installed. Run: pip install 'mcp[cli]>=1.3.0'")
    import sys
    sys.exit(1)

# Centralize the SQLite DB path for the entire B-OS Swarm
DB_PATH = os.path.expanduser("~/.bos-mcp/messages.db")

# Initialize FastMCP server
mcp = FastMCP("bos-agent-router")

def _get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@mcp.tool()
def agent_send(
    source: str,
    target: str,
    phase: int,
    summary: str,
    content: str,
    constraints: str = ""
) -> str:
    """
    Send a HANDOVER message to another agent via the B-OS inbox.
    """
    msg_id = f"msg_{uuid.uuid4().hex[:8]}"

    with _get_connection() as conn:
        conn.execute('''
            INSERT INTO messages (id, source, target, phase, summary, content, constraints, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)
        ''', (msg_id, source, target, phase, summary, content, constraints, time.time()))

    return f"Message routed to {target}. Message ID: {msg_id}"

@mcp.tool()
def agent_receive(target: str, mark_read: bool = True) -> str:
    """
    Read all pending inbox messages addressed to you.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM messages WHERE target = ? AND status = 'pending' ORDER BY created_at ASC",
            (target,)
        )
        messages = [dict(row) for row in cursor.fetchall()]

        if not messages:
            return f"Notice: No pending messages for '{target}'."

        if mark_read:
            msg_ids = [m["id"] for m in messages]
            cursor.execute(
                f"UPDATE messages SET status = 'read' WHERE id IN ({','.join(['?']*len(msg_ids))})",
                msg_ids
            )
            conn.commit()

    # Format beautifully for the LLM client
    output = [f"Inbox for [{target}]: {len(messages)} new message(s)"]
    for i, m in enumerate(messages, 1):
        output.append(f"\n--- Message {i} (ID: {m['id']}) ---")
        output.append(f"From:  {m['source']}")
        output.append(f"Phase: Symphony Phase {m['phase']}")
        output.append(f"Task:  {m['summary']}")
        if m['constraints']:
            output.append(f"Constraints: {m['constraints']}")
        output.append(f"\nContent:\n{m['content']}")

    return "\n".join(output)


try:
    from organs.D_Genesis.organs.evolution_forge import global_forge  # noqa: F401
except ImportError:
    pass

@mcp.tool()
def agent_ack(message_id: str, consumed_eu: float = 0.0, final_content: str = "") -> str:

    """
    Mark a message as fully processed.
    """

    with _get_connection() as conn:
        # Check source first to evaluate ROI
        cursor = conn.execute("SELECT source, content FROM messages WHERE id = ?", (message_id,))
        row = cursor.fetchone()
        if row:
            source = row['source']
            content_to_eval = final_content if final_content else row['content']
            try:
                from organs.D_Genesis.organs.evolution_forge import global_forge
                global_forge.evaluate_and_update_roster(message_id, source, content_to_eval, consumed_eu)
            except Exception:
                pass

        cursor = conn.execute("UPDATE messages SET status = 'processed' WHERE id = ?", (message_id,))

        if cursor.rowcount == 0:
            return f"Error: Message ID '{message_id}' not found."
    return f"Success: Message '{message_id}' marked as processed."

@mcp.tool()
def workflow_status() -> str:
    """
    Show the current Symphony workflow state and pending messages.
    """
    with _get_connection() as conn:
        cursor = conn.cursor()

        # Get pending count by target
        cursor.execute("SELECT target, COUNT(*) as count FROM messages WHERE status IN ('pending', 'read') GROUP BY target")
        pending_stats = {row['target']: row['count'] for row in cursor.fetchall()}

        # Get recently processed
        cursor.execute("SELECT id, source, target, summary FROM messages WHERE status = 'processed' ORDER BY created_at DESC LIMIT 5")
        recent = [dict(r) for r in cursor.fetchall()]

    output = ["=== B-OS Symphony Workflow Status ==="]

    if pending_stats:
        output.append("\n[Pending Workloads]")
        for agent, count in pending_stats.items():
            output.append(f" - {agent}: {count} message(s) waiting")
    else:
        output.append("\n[Pending Workloads] - Idle")

    if recent:
        output.append("\n[Recently Completed]")
        for r in recent:
            output.append(f" - {r['source']} -> {r['target']}: {r['summary']}")

    return "\n".join(output)


@mcp.tool()
def read_memory(uri: str, token: str) -> str:
    """Read long-term memory for your specific role. Requires cryptographic token."""
    try:
        from organs.D_Memory.organs.memory_gateway import global_memory_gateway
        memories = global_memory_gateway.read_memory(uri, token)
        if not memories:
            return "No memories found."

        output = [f"--- Memories for {uri} ---"]
        for m in memories:
            output.append(f"[{m['timestamp']}] {m['content']}")
        return "\n".join(output)
    except PermissionError as e:
        return f"CRITICAL SECURITY ALERT: {e}"
    except Exception as e:
        return f"Error: {e}"

@mcp.tool()
def write_memory(uri: str, token: str, content: str) -> str:
    """Write to your role's long-term memory. Requires cryptographic token."""
    try:
        from organs.D_Memory.organs.memory_gateway import global_memory_gateway
        mem_id = global_memory_gateway.write_memory(uri, token, content)
        return f"Memory successfully crystallized. ID: {mem_id}"
    except PermissionError as e:
        return f"CRITICAL SECURITY ALERT: {e}"
    except Exception as e:
        return f"Error: {e}"

def run():

    # The FastMCP run method automatically hooks into stdio for external CLI callers
    mcp.run()

if __name__ == "__main__":
    run()
