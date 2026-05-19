from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import json
import logging
import threading
from datetime import UTC, datetime

from organs.D_Memory.organs.storage_dal import SQLiteError, SQLiteRelationalProvider

try:
    from .role_profile import RoleProfile, RoleType
except ImportError:
    from organs.D_Memory.organs.role_profile import RoleProfile, RoleType

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "RoleStorage requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc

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

    def __init__(self, db_path: str) -> None:
        super().__init__()
        self.db_path = db_path
        self._provider = SQLiteRelationalProvider(db_path)
        self._lock = threading.RLock()
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the database with schema if needed"""
        with self._lock:
            try:
                # Enable foreign keys and WAL mode
                self._provider.execute("PRAGMA foreign_keys = ON;")
                self._provider.execute("PRAGMA journal_mode = WAL;")

                self._provider.execute(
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
                self._provider.execute(
                    "CREATE INDEX IF NOT EXISTS idx_role_type ON role_profiles(type)"
                )
                self._provider.execute(
                    "CREATE INDEX IF NOT EXISTS idx_role_status ON role_profiles(status)"
                )
                self._provider.execute(
                    "CREATE INDEX IF NOT EXISTS idx_role_updated ON role_profiles(updated_at)"
                )

                self._provider.execute(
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
                self._provider.execute(
                    "CREATE INDEX IF NOT EXISTS idx_audit_role ON role_audit_log(role_id)"
                )
                self._provider.execute(
                    "CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON role_audit_log(timestamp)"
                )
            except SQLiteError as e:
                logger.error(f"Failed to init role db: {e}")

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
            # Check existence
            if self._provider.fetch_one(
                "SELECT 1 FROM role_profiles WHERE role_id = ?", (profile.role_id,)
            ):
                raise DuplicateRoleError(f"Role {profile.role_id} already exists")

            try:
                # Insert
                self._provider.execute(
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
                self._provider.execute(
                    """
                    INSERT INTO role_audit_log (role_id, operation, timestamp)
                    VALUES (?, ?, ?)
                """,
                    (profile.role_id, "CREATE", datetime.now(UTC).timestamp()),
                )

                return profile.role_id

            except SQLiteError as e:
                raise RoleStorageError(f"Database error: {e}") from e

    def get(self, role_id: str) -> RoleProfile | None:
        """
        Get a role profile by ID.

        Returns:
            RoleProfile object or None if not found.
        """
        row = self._provider.fetch_one("SELECT * FROM role_profiles WHERE role_id = ?", (role_id,))

        if not row:
            return None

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
            if not self._provider.fetch_one(
                "SELECT 1 FROM role_profiles WHERE role_id = ?", (profile.role_id,)
            ):
                return False

            try:
                self._provider.execute(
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
                self._provider.execute(
                    """
                    INSERT INTO role_audit_log (role_id, operation, timestamp)
                    VALUES (?, ?, ?)
                """,
                    (profile.role_id, "UPDATE", datetime.now(UTC).timestamp()),
                )

                return True

            except SQLiteError as e:
                raise RoleStorageError(f"Update failed: {e}") from e

    def delete(self, role_id: str) -> bool:
        """
        Soft delete a role profile.

        Returns:
            True if deleted, False if not found.
        """
        with self._lock:
            if not self._provider.fetch_one(
                "SELECT 1 FROM role_profiles WHERE role_id = ?", (role_id,)
            ):
                return False

            try:
                # Soft delete: update status to 'deleted' and state json
                # First fetch the current state to modify it
                row = self._provider.fetch_one(
                    "SELECT state FROM role_profiles WHERE role_id = ?", (role_id,)
                )
                if row:
                    state_json = row["state"]
                    state_dict = json.loads(state_json)
                    state_dict["status"] = "deleted"
                    new_state_json = json.dumps(state_dict)

                    self._provider.execute(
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
                self._provider.execute(
                    """
                    INSERT INTO role_audit_log (role_id, operation, timestamp)
                    VALUES (?, ?, ?)
                """,
                    (role_id, "DELETE", datetime.now(UTC).timestamp()),
                )

                return True

            except SQLiteError as e:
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

        rows = self._provider.fetch_all(query, params)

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

        rows = self._provider.fetch_all(query, params)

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
