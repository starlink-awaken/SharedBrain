from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Immunity/organs/permission_checker.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""

import json
import logging

from nucleus.Z_Microkernel.utilities.sqlite_utils import (
    SQLiteError,
    create_connection,
    managed_connection,
)

from .role_permissions import Effect, RolePolicy

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class RolePermissionManager(BaseMembrane):
    """
    Manages loading and checking permissions for roles.
    """

    def __init__(self, db_path: str) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/permission_checker.py")
        self.db_path = db_path
        self._init_db()
        self._cache: dict[str, RolePolicy] = {}

    def _init_db(self) -> None:
        """Ensure permission tables exist"""
        try:
            with managed_connection(create_connection(self.db_path)) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS role_policies (
                        role_id TEXT PRIMARY KEY,
                        parent_role_id TEXT,
                        policy_json TEXT NOT NULL
                    )
                """
                )
        except SQLiteError as e:
            logger.error(f"Failed to init permissions db: {e}")

    def get_policy(self, role_id: str) -> RolePolicy | None:
        """Load policy for a role"""
        if role_id in self._cache:
            return self._cache[role_id]

        with managed_connection(create_connection(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT policy_json FROM role_policies WHERE role_id = ?", (role_id,))
            row = cursor.fetchone()

            if not row:
                return None

            policy_data = json.loads(row[0])
            policy = RolePolicy.from_dict(policy_data)
            self._cache[role_id] = policy
            return policy

    def save_policy(self, policy: RolePolicy) -> None:
        """Save policy for a role"""
        with managed_connection(create_connection(self.db_path)) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO role_policies (role_id, parent_role_id, policy_json)
                VALUES (?, ?, ?)
            """,
                (policy.role_id, policy.parent_role_id, json.dumps(policy.to_dict())),
            )
            conn.commit()

        self._cache[policy.role_id] = policy

    def check_permission(self, role_id: str, action: str, resource: str) -> bool:
        """
        Check if role has permission.
        Handles inheritance.
        """
        policy = self.get_policy(role_id)
        if not policy:
            return False

        # Check current policy
        result = policy.check_local(action, resource)

        # Explicit DENY or ALLOW returns immediately
        if result == Effect.DENY:
            return False
        if result == Effect.ALLOW:
            return True

        # If no match locally, check parent
        if policy.parent_role_id:
            return self.check_permission(policy.parent_role_id, action, resource)

        # Default deny
        return False
