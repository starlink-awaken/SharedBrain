"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.1
Owner: '@Sisyphus'
Layer: D-Memory
Summary: Memory gateway with HMAC token-based access control
Authority: AGENTS.md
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

import hashlib
import hmac
import logging
import os
import sqlite3
import time
import uuid
from typing import TypedDict

_log = logging.getLogger(__name__)

__all__ = ["MemoryGateway"]


class TokenSession(TypedDict):
    """Type-safe representation of an active memory token session."""

    worker_id: str
    role: str
    expiry: float
    db_path: str


class MemoryGateway:
    DEFAULT_TOKEN_EXPIRY: int = 3600  # seconds

    def __init__(self):
        self.secret_key = os.environ.get("BOS_MEMORY_SECRET", "dev_secret_key_123").encode()
        self.base_dir = os.path.expanduser("~/.bos-mcp/memories")
        os.makedirs(self.base_dir, exist_ok=True)

        # Token registry: token -> TokenSession
        self.active_tokens: dict[str, TokenSession] = {}

    @staticmethod
    def _validate_role_name(role: str) -> str:
        """Validate and normalize a role name to prevent path traversal.

        Args:
            role: Raw role name supplied by the caller.

        Returns:
            Normalized lowercase role name with spaces/hyphens replaced by underscores.

        Raises:
            ValueError: If the normalized name contains characters other than
                alphanumeric and underscore.
        """
        normalized = role.replace(" ", "_").replace("-", "_").lower()
        if not normalized.replace("_", "").isalnum():
            raise ValueError(
                f"Invalid role name: {role!r}. Only alphanumeric and underscore allowed."
            )
        return normalized

    def _generate_token(self, worker_id: str, role: str) -> str:
        """Generates a time-bound HMAC token for memory access."""
        safe_role = self._validate_role_name(role)
        payload = f"{worker_id}:{safe_role}:{time.time()}"
        signature = hmac.new(self.secret_key, payload.encode(), hashlib.sha256).hexdigest()
        token = f"{payload}:{signature}"

        self.active_tokens[token] = TokenSession(
            worker_id=worker_id,
            role=safe_role,
            expiry=time.time() + self.DEFAULT_TOKEN_EXPIRY,
            db_path=os.path.join(self.base_dir, f"{safe_role}.db"),
        )
        return token

    def issue_access_pass(self, worker_id: str, role: str) -> tuple[str, str]:
        """
        Called by Orchestrator before spawning a Worker.

        Args:
            worker_id: Unique identifier of the worker requesting access.
            role: Role name that determines which memory partition is accessed.

        Returns:
            Tuple of ``(uri, token)`` where the Worker only ever sees these two
            values — the raw DB path is never exposed.

        Raises:
            ValueError: If *role* contains illegal characters.
        """
        safe_role = self._validate_role_name(role)
        token = self._generate_token(worker_id, safe_role)
        uri = f"bos://memory/{safe_role}"

        # Ensure the backing DB exists physically for this role
        db_path = self.active_tokens[token]["db_path"]
        if not os.path.exists(db_path):
            self._init_db(db_path)

        _log.info(f"🔑 [D-Memory] Issued cryptographic pass for {worker_id} (Role: {safe_role})")
        return uri, token

    def _verify_token(self, token: str) -> TokenSession:
        if token not in self.active_tokens:
            raise PermissionError("Invalid or forged memory token.")

        session = self.active_tokens[token]
        if time.time() > session["expiry"]:
            del self.active_tokens[token]
            raise PermissionError("Memory token expired.")

        return session

    def _init_db(self, path: str) -> None:
        with sqlite3.connect(path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS memories"
                " (id TEXT PRIMARY KEY, content TEXT, timestamp REAL)"
            )
            conn.commit()

    # --- RPC Methods exposed via MCP Server later ---

    def read_memory(self, uri: str, token: str, limit: int = 10) -> list[dict]:
        """
        Read the most recent memories accessible via *token*.

        Args:
            uri:   Memory URI (must match the token's allowed scope).
            token: HMAC access token issued by :meth:`issue_access_pass`.
            limit: Maximum number of records to return (default: 10).

        Returns:
            List of dicts with keys ``id``, ``content``, and ``timestamp``,
            ordered by descending timestamp.

        Raises:
            PermissionError: If *token* is invalid, expired, or the *uri* is
                outside the token's allowed scope.
        """
        session = self._verify_token(token)
        expected_uri = f"bos://memory/{session['role']}"
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        with sqlite3.connect(session["db_path"]) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, content, timestamp FROM memories"
                " ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            )
            return [{"id": r[0], "content": r[1], "timestamp": r[2]} for r in cursor.fetchall()]

    def write_memory(self, uri: str, token: str, content: str) -> str:
        """
        Persist a new memory entry.

        Args:
            uri:     Memory URI (must match the token's allowed scope).
            token:   HMAC access token issued by :meth:`issue_access_pass`.
            content: Text content to store.

        Returns:
            The 8-character hex ID assigned to the new memory record.

        Raises:
            PermissionError: If *token* is invalid, expired, or the *uri* is
                outside the token's allowed scope.
        """
        session = self._verify_token(token)
        expected_uri = f"bos://memory/{session['role']}"
        if not uri.startswith(expected_uri):
            raise PermissionError("Token does not grant access to this memory URI.")

        mem_id = uuid.uuid4().hex[:8]
        with sqlite3.connect(session["db_path"]) as conn:
            conn.execute(
                "INSERT INTO memories (id, content, timestamp) VALUES (?, ?, ?)",
                (mem_id, content, time.time()),
            )
            conn.commit()
        return mem_id


# Singleton instance to be imported by the MCP server
global_memory_gateway = MemoryGateway()
