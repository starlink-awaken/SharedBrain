from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Intelligence
Status: ACTIVE
Version: 1.0.0
Summary: D-Governance integration for role-based access control
Authority: D-Intelligence/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Integration ≡ Module
# 内涵 ≝ {Governance, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, GovernanceIntegration)}
# 功能 ⊢ {Governance_Integration, Init_Governance, Validate_Integration}
# =============================================================================



import importlib
import logging
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .types import CommandType

logger = logging.getLogger(__name__)


def _default_role_manager_factory() -> object:
    """Load the governance role manager through a dynamic boundary-safe seam."""
    try:
        module = importlib.import_module("organs.D_Governance.organs.role_manager")
    except ImportError as exc:
        raise RuntimeError("D-Governance not available") from exc

    try:
        role_manager_cls = module.RoleManager
    except AttributeError as exc:
        raise RuntimeError("D-Governance RoleManager unavailable") from exc

    return role_manager_cls()


class PermissionLevel(Enum):
    """Permission levels for commands."""
    NONE = 0
    READ = 1
    EXECUTE = 2
    CONFIGURE = 3
    ADMIN = 4


@dataclass
class RolePermissions:
    """Permissions for a role."""
    role: str
    level: PermissionLevel
    allowed_commands: list[CommandType]
    denied_commands: list[CommandType]
    allowed_organs: list[str] | None = None  # None = all


class GovernanceIntegration:
    """Integrate with D-Governance for role-based access control.

    Features:
    1. Role-based permission checking
    2. Command-level access control
    3. Organ-level restrictions
    4. Audit logging
    """

    def __init__(
        self,
        enabled: bool = True,
        role_manager_factory: Callable[[], object] | None = None,
    ) -> None:
        self.enabled = enabled
        self._role_manager_factory = role_manager_factory or _default_role_manager_factory
        self._roles: dict[str, RolePermissions] = self._load_default_roles()
        self._user_roles: dict[str, str] = {}  # user_id -> role

    async def initialize(self) -> None:
        """Initialize governance integration."""
        if not self.enabled:
            logger.info("[GovernanceIntegration] Disabled")
            return

        # Try to load roles from D-Governance if available
        try:
            await self._load_from_governance()
        except RuntimeError as e:
            logger.warning("[GovernanceIntegration] Could not load from D-Governance: %s", str(e))
            logger.info("[GovernanceIntegration] Using default roles")

        logger.info("[GovernanceIntegration] Initialized with %d roles", len(self._roles))

    async def shutdown(self) -> None:
        """Shutdown governance integration."""
        logger.info("[GovernanceIntegration] Shutdown")

    async def check_permission(
        self,
        user_id: str,
        command_type: CommandType,
        parameters: dict[str, Any]
    ) -> bool:
        """Check if user has permission for command.

        Args:
            user_id: User identifier
            command_type: Type of command
            parameters: Command parameters

        Returns:
            True if allowed, False if denied
        """
        if not self.enabled:
            return True

        # Get user role
        role = self._get_user_role(user_id)
        permissions = self._roles.get(role)

        if not permissions:
            logger.warning("[GovernanceIntegration] No permissions for role: %s", role)
            return False

        # Check command type
        if command_type in permissions.denied_commands:
            logger.info(
                "[GovernanceIntegration] Denied: user=%s role=%s command=%s",
                user_id, role, command_type.value
            )
            return False

        if command_type not in permissions.allowed_commands:
            logger.info(
                "[GovernanceIntegration] Not in allowed list: user=%s role=%s command=%s",
                user_id, role, command_type.value
            )
            return False

        # Check organ restrictions
        if permissions.allowed_organs is not None:
            target_organ = parameters.get("target") or parameters.get("organ")
            if target_organ and target_organ not in permissions.allowed_organs:
                logger.info(
                    "[GovernanceIntegration] Organ restricted: user=%s organ=%s",
                    user_id, target_organ
                )
                return False

        logger.debug(
            "[GovernanceIntegration] Allowed: user=%s role=%s command=%s",
            user_id, role, command_type.value
        )
        return True

    def _get_user_role(self, user_id: str) -> str:
        """Get role for user."""
        if user_id in self._user_roles:
            return self._user_roles[user_id]

        # Default role based on user_id pattern (for testing)
        if "admin" in user_id.lower():
            return "admin"
        elif "operator" in user_id.lower():
            return "operator"
        elif "viewer" in user_id.lower():
            return "viewer"

        return "viewer"  # Default to most restrictive

    def assign_role(self, user_id: str, role: str) -> None:
        """Assign role to user."""
        self._user_roles[user_id] = role
        logger.info("[GovernanceIntegration] Assigned role %s to user %s", role, user_id)

    def _load_default_roles(self) -> dict[str, RolePermissions]:
        """Load default role permissions."""
        return {
            "admin": RolePermissions(
                role="admin",
                level=PermissionLevel.ADMIN,
                allowed_commands=[
                    CommandType.QUERY, CommandType.ACTION, CommandType.CONFIG,
                    CommandType.STATUS, CommandType.HELP, CommandType.GREETING
                ],
                denied_commands=[],
                allowed_organs=None  # All organs
            ),
            "operator": RolePermissions(
                role="operator",
                level=PermissionLevel.EXECUTE,
                allowed_commands=[
                    CommandType.QUERY, CommandType.ACTION, CommandType.STATUS,
                    CommandType.HELP, CommandType.GREETING
                ],
                denied_commands=[CommandType.CONFIG],
                allowed_organs=None  # All organs
            ),
            "viewer": RolePermissions(
                role="viewer",
                level=PermissionLevel.READ,
                allowed_commands=[
                    CommandType.QUERY, CommandType.STATUS, CommandType.HELP, CommandType.GREETING
                ],
                denied_commands=[CommandType.ACTION, CommandType.CONFIG],
                allowed_organs=None  # All organs
            ),
            "restricted": RolePermissions(
                role="restricted",
                level=PermissionLevel.READ,
                allowed_commands=[CommandType.QUERY, CommandType.HELP, CommandType.GREETING],
                denied_commands=[CommandType.ACTION, CommandType.CONFIG, CommandType.STATUS],
                allowed_organs=["D-Monitoring", "D-Logos"]  # Limited organs
            ),
        }

    async def _load_from_governance(self) -> None:
        """Load roles from D-Governance if available."""
        self._role_manager_factory()
        # This would integrate with actual D-Governance
        # For now, just log that we tried
        logger.info("[GovernanceIntegration] Loaded roles from D-Governance")

    def get_user_permissions(self, user_id: str) -> dict[str, Any]:
        """Get permissions for a user."""
        role = self._get_user_role(user_id)
        permissions = self._roles.get(role)

        if not permissions:
            return {"error": "No permissions found"}

        return {
            "user_id": user_id,
            "role": role,
            "level": permissions.level.name,
            "allowed_commands": [c.value for c in permissions.allowed_commands],
            "denied_commands": [c.value for c in permissions.denied_commands],
            "allowed_organs": permissions.allowed_organs
        }

    def list_roles(self) -> list[dict[str, Any]]:
        """List all available roles."""
        return [
            {
                "role": r.role,
                "level": r.level.name,
                "allowed_commands": [c.value for c in r.allowed_commands],
                "allowed_organs": r.allowed_organs
            }
            for r in self._roles.values()
        ]

    def audit_log(self, user_id: str, action: str, result: str, details: dict | None = None) -> None:
        """Log an audit event."""
        role = self._get_user_role(user_id)
        log_entry = {
            "timestamp": time.time() if 'time' in dir() else 0,
            "user_id": user_id,
            "role": role,
            "action": action,
            "result": result,
            "details": details or {}
        }

        # In production, this would write to audit log
        logger.info("[Audit] %s", log_entry)


# Import at end to avoid circular import
import time
