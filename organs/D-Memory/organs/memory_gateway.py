import hashlib
import hmac
import logging
import os
import sqlite3
import time
import uuid


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/organs/memory_gateway.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
D-Memory: Holographic Memory Gateway
Implements Cryptographic URI Mediation for Memory Access.
Never exposes raw DB paths to external workers.
"""
_log = logging.getLogger(__name__)


logger = logging.getLogger("bos.memory.gateway")


class MemoryGateway:
    def __init__(self):
        self.secret_key = os.environ.get("BOS_MEMORY_SECRET", "dev_secret_key_123").encode()
        self.base_dir = os.path.expanduser("~/.bos-mcp/memories")
        os.makedirs(self.base_dir, exist_ok=True)

        # Token registry: token -> {worker_id, role, expiry, permission}
        self.active_tokens = {}

    def _generate_token(self, worker_id: str, role: str) -> str:
        """Generates a time-bound HMAC token for memory access."""
        payload = f"{worker_id}:{role}:{time.time()}"
        signature = hmac.new(self.secret_key, payload.encode(), hashlib.sha256).hexdigest()
        token = f"{payload}:{signature}"

        self.active_tokens[token] = {
            "worker_id": worker_id,
            "role": role,
            "expiry": time.time() + 3600,  # 1 hour valid
            "db_path": os.path.join(self.base_dir, f"{role.lower().replace(' ', '_')}.db"),
        }
        return token

    def issue_access_pass(self, worker_id: str, role: str) -> tuple[str, str]:
        """
        Called by Orchestrator before spawning a Worker.
        Returns (URI, Token). The Worker only sees these.
        """
        token = self._generate_token(worker_id, role)
        uri = f"bos://memory/{role.lower().replace(' ', '_')}"

        # Ensure the backing DB exists physically for this role
        db_path = self.active_tokens[token]["db_path"]
        if not os.path.exists(db_path):
            self._init_db(db_path)

        logger.info(f"🔑 [D-Memory] Issued cryptographic pass for {worker_id} (Role: {role})")
        return uri, token

    def _verify_token(self, token: str) -> dict:
        if token not in self.active_tokens:
            raise PermissionError("Invalid or forged memory token.")

        session = self.active_tokens[token]
        if time.time() > session["expiry"]:
            del self.active_tokens[token]
            raise PermissionError("Memory token expired.")

        return session

    def _init_db(self, path: str):
        conn = sqlite3.connect(path)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS memories (id TEXT PRIMARY KEY, content TEXT, timestamp REAL)"
        )
        conn.commit()
        conn.close()

    # --- RPC Methods exposed via MCP Server later ---

    def read_memory(self, uri: str, token: str) -> list[dict]:
        session = self._verify_token(token)
        # Validate URI matches the token's allowed DB
        expected_uri = f"bos://memory/{session['role'].lower().replace(' ', '_')}"
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        conn = sqlite3.connect(session["db_path"])
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, content, timestamp FROM memories ORDER BY timestamp DESC LIMIT 10"
        )
        results = [{"id": r[0], "content": r[1], "timestamp": r[2]} for r in cursor.fetchall()]
        conn.close()
        return results

    def write_memory(self, uri: str, token: str, content: str) -> str:
        session = self._verify_token(token)
        expected_uri = f"bos://memory/{session['role'].lower().replace(' ', '_')}"
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        mem_id = uuid.uuid4().hex[:8]
        conn = sqlite3.connect(session["db_path"])
        conn.execute(
            "INSERT INTO memories (id, content, timestamp) VALUES (?, ?, ?)",
            (mem_id, content, time.time()),
        )
        conn.commit()
        conn.close()
        return mem_id


# Singleton instance to be imported by the MCP server
global_memory_gateway = MemoryGateway()
