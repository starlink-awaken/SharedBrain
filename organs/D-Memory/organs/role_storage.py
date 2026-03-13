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
    from .role_profile import RoleProfile, RoleType
except ImportError:
    from organs.D_Memory.organs.role_profile import RoleProfile, RoleType

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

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
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 🗄️ 角色存储 (Role Storage)
# 目的: 实现角色配置文件的 SQLite 持久化存储引擎

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class RoleStorageError(Exception):
    """Base exception for RoleStorage"""

    pass


class DuplicateRoleError(RoleStorageError):
    """Role already exists"""

    pass


class RoleNotFoundError(RoleStorageError):
    """Role not found"""

    pass


class RoleStorage(BaseMembrane):
    """
    Storage engine for Role Profiles.
    Handles CRUD operations with SQLite persistence.
    """

    def __init__(self, db_path: str):
        super().__init__()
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

                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS role_profiles (
                            role_id TEXT PRIMARY KEY,
                            name TEXT NOT NULL,
                            type TEXT NOT NULL,
                            version TEXT NOT NULL,
                            created_at TEXT NOT NULL,
                            updated_at TEXT NOT NULL,
                            personality TEXT NOT NULL,
                            permissions TEXT NOT NULL,
                            state TEXT NOT NULL,
                            metadata TEXT,
                            status TEXT NOT NULL,
                            last_active REAL NOT NULL
                        )
                    """
                    )
                    conn.execute("CREATE INDEX IF NOT EXISTS idx_role_type ON role_profiles(type)")
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_role_status ON role_profiles(status)"
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_role_updated ON role_profiles(updated_at)"
                    )

                    conn.execute(
                        """
                        CREATE TABLE IF NOT EXISTS role_audit_log (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            role_id TEXT NOT NULL,
                            operation TEXT NOT NULL,
                            timestamp REAL NOT NULL,
                            details TEXT,
                            FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
                        )
                    """
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_audit_role ON role_audit_log(role_id)"
                    )
                    conn.execute(
                        "CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON role_audit_log(timestamp)"
                    )
                    conn.commit()
                except sqlite3.Error as e:
                    logger.error(f"Failed to init role db: {e}")

    @contextmanager
    def _get_conn(self):
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        with managed_connection(conn) as managed:
            yield managed

    def create(self, profile: RoleProfile) -> str:
        """
        Create a new role profile.

        Args:
            profile: The RoleProfile object to save.

        Returns:
            The role_id of the created profile.

        Raises:
            DuplicateRoleError: If role_id already exists.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    # Check existence
                    cursor.execute(
                        "SELECT 1 FROM role_profiles WHERE role_id = ?", (profile.role_id,)
                    )
                    if cursor.fetchone():
                        raise DuplicateRoleError(f"Role {profile.role_id} already exists")

                    # Insert
                    cursor.execute(
                        """
                        INSERT INTO role_profiles (
                            role_id, name, type, version, created_at, updated_at,
                            personality, permissions, state, metadata,
                            status, last_active
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                        (
                            profile.role_id,
                            profile.name,
                            profile.type.value,
                            profile.version,
                            profile.created_at.isoformat(),
                            profile.updated_at.isoformat(),
                            json.dumps(profile.personality.to_dict()),
                            json.dumps(profile.permissions.to_dict()),
                            json.dumps(profile.state.to_dict()),
                            json.dumps(profile.metadata),
                            profile.state.status,
                            profile.state.last_active.timestamp(),
                        ),
                    )

                    # Log audit
                    cursor.execute(
                        """
                        INSERT INTO role_audit_log (role_id, operation, timestamp)
                        VALUES (?, ?, ?)
                    """,
                        (profile.role_id, "CREATE", datetime.now(UTC).timestamp()),
                    )

                    conn.commit()
                    return profile.role_id

                except sqlite3.IntegrityError as e:
                    conn.rollback()
                    raise RoleStorageError(f"Database error: {e}") from e
                except Exception as e:
                    conn.rollback()
                    raise e

    def get(self, role_id: str) -> RoleProfile | None:
        """
        Get a role profile by ID.

        Returns:
            RoleProfile object or None if not found.
        """
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM role_profiles WHERE role_id = ?", (role_id,))
            row = cursor.fetchone()

            if not row:
                return None

            # Convert row to dict
            data = dict(row)

            # Parse JSON fields
            try:
                data["personality"] = json.loads(data["personality"])
                data["permissions"] = json.loads(data["permissions"])
                data["state"] = json.loads(data["state"])
                data["metadata"] = json.loads(data["metadata"]) if data["metadata"] else {}

                return RoleProfile.from_dict(data)
            except (json.JSONDecodeError, ValueError, KeyError) as e:
                logger.error(f"Failed to parse role data for {role_id}: {e}")
                return None

    def update(self, profile: RoleProfile) -> bool:
        """
        Update an existing role profile.

        Returns:
            True if updated, False if not found.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    # Check existence
                    cursor.execute(
                        "SELECT 1 FROM role_profiles WHERE role_id = ?", (profile.role_id,)
                    )
                    if not cursor.fetchone():
                        return False

                    # Update
                    cursor.execute(
                        """
                        UPDATE role_profiles SET
                            name = ?, type = ?, version = ?, updated_at = ?,
                            personality = ?, permissions = ?, state = ?, metadata = ?,
                            status = ?, last_active = ?
                        WHERE role_id = ?
                    """,
                        (
                            profile.name,
                            profile.type.value,
                            profile.version,
                            datetime.now(UTC).isoformat(),
                            json.dumps(profile.personality.to_dict()),
                            json.dumps(profile.permissions.to_dict()),
                            json.dumps(profile.state.to_dict()),
                            json.dumps(profile.metadata),
                            profile.state.status,
                            profile.state.last_active.timestamp(),
                            profile.role_id,
                        ),
                    )

                    # Log audit
                    cursor.execute(
                        """
                        INSERT INTO role_audit_log (role_id, operation, timestamp)
                        VALUES (?, ?, ?)
                    """,
                        (profile.role_id, "UPDATE", datetime.now(UTC).timestamp()),
                    )

                    conn.commit()
                    return True

                except Exception as e:
                    conn.rollback()
                    raise RoleStorageError(f"Update failed: {e}") from e

    def delete(self, role_id: str) -> bool:
        """
        Soft delete a role profile.

        Returns:
            True if deleted, False if not found.
        """
        with self._lock:
            with self._get_conn() as conn:
                try:
                    cursor = conn.cursor()

                    cursor.execute("SELECT 1 FROM role_profiles WHERE role_id = ?", (role_id,))
                    if not cursor.fetchone():
                        return False

                    # Soft delete: update status to 'deleted' and state json
                    # First fetch the current state to modify it
                    cursor.execute("SELECT state FROM role_profiles WHERE role_id = ?", (role_id,))
                    row = cursor.fetchone()
                    if row:
                        state_json = row["state"]
                        state_dict = json.loads(state_json)
                        state_dict["status"] = "deleted"
                        new_state_json = json.dumps(state_dict)

                        cursor.execute(
                            """
                            UPDATE role_profiles SET
                                status = 'deleted',
                                state = ?,
                                updated_at = ?
                            WHERE role_id = ?
                        """,
                            (new_state_json, datetime.now(UTC).isoformat(), role_id),
                        )

                    # Log audit
                    cursor.execute(
                        """
                        INSERT INTO role_audit_log (role_id, operation, timestamp)
                        VALUES (?, ?, ?)
                    """,
                        (role_id, "DELETE", datetime.now(UTC).timestamp()),
                    )

                    conn.commit()
                    return True

                except Exception as e:
                    conn.rollback()
                    raise RoleStorageError(f"Delete failed: {e}") from e

    def list_roles(
        self,
        role_type: RoleType | None = None,
        status: str = "active",
        limit: int = 100,
        offset: int = 0,
    ) -> list[RoleProfile]:
        """
        List roles with filtering.
        """
        query = "SELECT * FROM role_profiles WHERE 1=1"
        params = []

        if role_type:
            query += " AND type = ?"
            params.append(role_type.value)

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
                    data = dict(row)
                    data["personality"] = json.loads(data["personality"])
                    data["permissions"] = json.loads(data["permissions"])
                    data["state"] = json.loads(data["state"])
                    data["metadata"] = json.loads(data["metadata"]) if data["metadata"] else {}
                    results.append(RoleProfile.from_dict(data))
                except (json.JSONDecodeError, ValueError, KeyError):
                    continue

            return results

    def search(self, name_query: str, limit: int = 100) -> list[RoleProfile]:
        """基于名称模糊搜索角色"""
        query = "SELECT * FROM role_profiles WHERE name LIKE ? AND status != 'deleted' ORDER BY last_active DESC LIMIT ?"
        params = [f"%{name_query}%", limit]

        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()

            results = []
            for row in rows:
                try:
                    data = dict(row)
                    data["personality"] = json.loads(data["personality"])
                    data["permissions"] = json.loads(data["permissions"])
                    data["state"] = json.loads(data["state"])
                    data["metadata"] = json.loads(data["metadata"]) if data["metadata"] else {}
                    results.append(RoleProfile.from_dict(data))
                except (json.JSONDecodeError, ValueError, KeyError, AttributeError):
                    continue
            return results
