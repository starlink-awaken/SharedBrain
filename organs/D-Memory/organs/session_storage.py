"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import json
import logging
import sqlite3
import threading
from contextlib import contextmanager
from datetime import UTC, datetime

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True


"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Session Storage ≡ Module
# 内涵 ≝ {Session, Storage}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, SessionStorage)}
# 功能 ⊢ {Session_Storage, Init_Session, Validate_Storage}
# =============================================================================

# 🗄️ 会话存储 (Session Storage)
# 目的: 实现 Role-Worker 会话的 SQLite 持久化存储引擎

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class SessionStorageError(Exception):
    """Base exception for SessionStorage"""

    pass


class SessionNotFoundError(SessionStorageError):
    """Session not found"""

    pass


class RoleWorkerSession(BaseMembrane):
    """角色-Worker 会话数据结构"""

    def __init__(
        self,
        session_id: str,
        role_id: str,
        worker_id: str,
        started_at: datetime,
        last_active: datetime,
        state_snapshot: dict | None = None,
        status: str = "active",
        memory_context_loaded: bool = False,
        memory_context_dump: dict | None = None,
    ):
        super().__init__()
        self.session_id = session_id
        self.role_id = role_id
        self.worker_id = worker_id
        self.started_at = started_at
        self.last_active = last_active
        self.state_snapshot = state_snapshot or {}
        self.status = status
        self.memory_context_loaded = memory_context_loaded
        self.memory_context_dump = memory_context_dump or {}

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "session_id": self.session_id,
            "role_id": self.role_id,
            "worker_id": self.worker_id,
            "started_at": self.started_at.isoformat(),
            "last_active": self.last_active.isoformat(),
            "state_snapshot": self.state_snapshot,
            "memory_context_dump": self.memory_context_dump,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> RoleWorkerSession:
        """从字典格式创建实例"""
        started_at = data.get("started_at")
        if isinstance(started_at, str):
            started_at = datetime.fromisoformat(started_at)
        elif not isinstance(started_at, datetime):
            started_at = datetime.now(UTC)

        last_active = data.get("last_active")
        if isinstance(last_active, str):
            last_active = datetime.fromisoformat(last_active)
        elif not isinstance(last_active, datetime):
            last_active = datetime.now(UTC)

        return cls(
            session_id=data["session_id"],
            role_id=data["role_id"],
            worker_id=data["worker_id"],
            started_at=started_at,
            last_active=last_active,
            state_snapshot=data.get("state_snapshot", {}),
            memory_context_dump=data.get("memory_context_dump", {}),
            status=data.get("status", "active"),
        )


class SessionStorage(BaseMembrane):
    """
    Storage engine for Role-Worker Sessions.
    Handles CRUD operations with SQLite persistence.
    """

    def __init__(self, db_path: str):
        super().__init__(metadata_path="organs/D-Memory/organs/session_storage.py")
        self.db_path = db_path
        self._lock = threading.RLock()
        self._init_db()

    def _init_db(self):
        """Initialize the database with schema if needed"""
        with self._lock:
            with managed_connection(sqlite3.connect(self.db_path)) as conn:
                try:
                    # Enable foreign keys and WAL mode
                    conn.execute("PRAGMA foreign_keys = ON;")
                    conn.execute("PRAGMA journal_mode = WAL;")

                    # Create sessions table
                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS role_worker_sessions (
                            session_id TEXT PRIMARY KEY,
                            role_id TEXT NOT NULL,
                            worker_id TEXT NOT NULL,
                            started_at TEXT NOT NULL,
                            last_active TEXT NOT NULL,
                            state_snapshot TEXT,
                            memory_context_dump TEXT,
                            status TEXT NOT NULL,
                            ended_at TEXT,
                            FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
                        )
                    """
                    )

                    # Create indexes
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_session_role ON role_worker_sessions(role_id)"
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_session_worker ON role_worker_sessions(worker_id)"
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_session_status ON role_worker_sessions(status)"
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_session_last_active ON role_worker_sessions(last_active)"
                    )

                    conn.commit()
                except Exception as e:
                    logger.error(f"Failed to init session db: {e}")
                    raise

    @contextmanager
    def _get_conn(self):
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        with managed_connection(conn) as managed:
            yield managed

    def create(self, session: RoleWorkerSession) -> str:
        """
        Create a new session.

        Args:
            session: The RoleWorkerSession object to save.

        Returns:
            The session_id of the created session.

        Raises:
            SessionStorageError: If session_id already exists.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    # Check existence
                    cursor.execute(
                        "SELECT 1 FROM role_worker_sessions WHERE session_id = ?",
                        (session.session_id,),
                    )
                    if cursor.fetchone():
                        raise SessionStorageError(f"Session {session.session_id} already exists")

                    # Insert
                    cursor.execute(
                        """
                        INSERT INTO role_worker_sessions (
                            session_id, role_id, worker_id, started_at, last_active,
                            state_snapshot, memory_context_dump, status, ended_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            session.session_id,
                            session.role_id,
                            session.worker_id,
                            session.started_at.isoformat(),
                            session.last_active.isoformat(),
                            json.dumps(session.state_snapshot),
                            json.dumps(session.memory_context_dump),
                            session.status,
                            None,
                        ),
                    )

                    conn.commit()
                    return session.session_id

                except sqlite3.IntegrityError as e:
                    conn.rollback()
                    raise SessionStorageError(f"Database error: {e}") from e
                except Exception as e:
                    conn.rollback()
                    raise SessionStorageError(f"Failed to create session: {e}") from e

    def get(self, session_id: str) -> RoleWorkerSession | None:
        """
        Get a session by ID.

        Returns:
            RoleWorkerSession object or None if not found.
        """
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM role_worker_sessions WHERE session_id = ?",
                (session_id,),
            )
            row = cursor.fetchone()

            if not row:
                return None

            return self._row_to_session(row)

    def update(self, session: RoleWorkerSession) -> bool:
        """
        Update an existing session.

        Returns:
            True if updated, False if not found.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    # Check existence
                    cursor.execute(
                        "SELECT 1 FROM role_worker_sessions WHERE session_id = ?",
                        (session.session_id,),
                    )
                    if not cursor.fetchone():
                        return False

                    # Update
                    cursor.execute(
                        """
                        UPDATE role_worker_sessions SET
                            role_id = ?, worker_id = ?, started_at = ?, last_active = ?,
                            state_snapshot = ?, memory_context_dump = ?, status = ?, ended_at = ?
                        WHERE session_id = ?
                    """,
                        (
                            session.role_id,
                            session.worker_id,
                            session.started_at.isoformat(),
                            session.last_active.isoformat(),
                            json.dumps(session.state_snapshot),
                            json.dumps(session.memory_context_dump),
                            session.status,
                            session.ended_at.isoformat()
                            if hasattr(session, "ended_at") and session.ended_at
                            else None,
                            session.session_id,
                        ),
                    )

                    conn.commit()
                    return True

                except Exception as e:
                    conn.rollback()
                    raise SessionStorageError(f"Failed to update session: {e}") from e

    def delete(self, session_id: str) -> bool:
        """
        Delete a session.

        Returns:
            True if deleted, False if not found.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    cursor.execute(
                        "SELECT 1 FROM role_worker_sessions WHERE session_id = ?",
                        (session_id,),
                    )
                    if not cursor.fetchone():
                        return False

                    cursor.execute(
                        "DELETE FROM role_worker_sessions WHERE session_id = ?",
                        (session_id,),
                    )

                    conn.commit()
                    return True

                except Exception as e:
                    conn.rollback()
                    raise SessionStorageError(f"Failed to delete session: {e}") from e

    def end_session(self, session_id: str) -> bool:
        """
        End a session by setting ended_at timestamp and status.

        Returns:
            True if ended, False if not found.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    cursor.execute(
                        "SELECT 1 FROM role_worker_sessions WHERE session_id = ? AND status = ?",
                        (session_id, "active"),
                    )
                    if not cursor.fetchone():
                        return False

                    ended_at = datetime.now(UTC).isoformat()
                    cursor.execute(
                        """
                        UPDATE role_worker_sessions SET
                            status = 'ended',
                            ended_at = ?
                        WHERE session_id = ?
                    """,
                        (ended_at, session_id),
                    )

                    conn.commit()
                    return True

                except Exception as e:
                    conn.rollback()
                    raise SessionStorageError(f"Failed to end session: {e}") from e

    def list_sessions(
        self,
        role_id: str | None = None,
        worker_id: str | None = None,
        status: str = "active",
        limit: int = 100,
        offset: int = 0,
    ) -> list[RoleWorkerSession]:
        """
        List sessions with filtering.
        """
        query = "SELECT * FROM role_worker_sessions WHERE 1=1"
        params = []

        if role_id:
            query += " AND role_id = ?"
            params.append(role_id)

        if worker_id:
            query += " AND worker_id = ?"
            params.append(worker_id)

        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY last_active DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()

            results = []
            for row in rows:
                try:
                    results.append(self._row_to_session(row))
                except (TypeError, ValueError, KeyError, AttributeError) as e:
                    logger.error(f"Failed to parse session row: {e}")
                    continue

            return results

    def cleanup_expired_sessions(self, timeout_seconds: int = 3600) -> int:
        """
        Clean up expired sessions (sessions inactive for timeout_seconds).

        Args:
            timeout_seconds: Timeout in seconds (default: 1 hour)

        Returns:
            Number of sessions cleaned up.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    # Find expired sessions
                    timeout_timestamp = datetime.now(UTC).timestamp() - timeout_seconds

                    cursor.execute(
                        """
                        SELECT session_id FROM role_worker_sessions
                        WHERE status = 'active'
                        AND datetime(last_active) < datetime(?)
                        """,
                        (datetime.fromtimestamp(timeout_timestamp, tz=UTC).isoformat(),),
                    )

                    expired_sessions = [row[0] for row in cursor.fetchall()]

                    # End all expired sessions
                    ended_at = datetime.now(UTC).isoformat()
                    cursor.execute(
                        """
                        UPDATE role_worker_sessions
                        SET status = 'expired', ended_at = ?
                        WHERE session_id IN ({})
                        """.format(",".join(["?"] * len(expired_sessions))),
                        [ended_at] + expired_sessions,
                    )

                    conn.commit()
                    return len(expired_sessions)

                except Exception as e:
                    conn.rollback()
                    raise SessionStorageError(f"Failed to cleanup expired sessions: {e}") from e

    def _row_to_session(self, row) -> RoleWorkerSession:
        """Convert database row to RoleWorkerSession object"""
        data = dict(row)

        return RoleWorkerSession(
            session_id=data["session_id"],
            role_id=data["role_id"],
            worker_id=data["worker_id"],
            started_at=datetime.fromisoformat(data["started_at"]),
            last_active=datetime.fromisoformat(data["last_active"]),
            state_snapshot=json.loads(data["state_snapshot"]) if data["state_snapshot"] else {},
            memory_context_dump=json.loads(data["memory_context_dump"])
            if data["memory_context_dump"]
            else {},
            status=data["status"],
        )

    def validate_internal_state(self) -> bool:
        """Verify the storage database is accessible."""
        try:
            with self._lock:
                with managed_connection(sqlite3.connect(self.db_path)) as conn:
                    conn.execute("SELECT 1")
            return True
        except sqlite3.Error:
            return False
