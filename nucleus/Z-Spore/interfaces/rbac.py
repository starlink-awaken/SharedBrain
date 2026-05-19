from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


"""Role-Based Access Control for SharedBrain B-OS."""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# RBACManager ≡ Module
# 内涵 ≝ {Permission, Role, Principal, RBACManager, AccessDeniedError}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RBAC)}
# 功能 ⊢ {Register_Principal, Assign_Role, Check_Permission, Require_Permission}
# =============================================================================


import threading
from dataclasses import dataclass, field
from enum import StrEnum

# DI Container support
try:
    from nucleus.Z_Microkernel.infrastructure.di_container import DIContainer

    HAS_DI_CONTAINER = True
except ImportError:
    HAS_DI_CONTAINER = False


class Permission(StrEnum):
    # EU operations
    EU_DEDUCT = "eu:deduct"
    EU_RESET = "eu:reset"
    EU_VIEW = "eu:view"
    # Plugin operations
    PLUGIN_INSTALL = "plugin:install"
    PLUGIN_REMOVE = "plugin:remove"
    PLUGIN_EXECUTE = "plugin:execute"
    # Federation
    FEDERATION_CONNECT = "federation:connect"
    FEDERATION_ROUTE = "federation:route"
    # System admin
    TENANT_CREATE = "tenant:create"
    TENANT_UPDATE = "tenant:update"
    SYSTEM_HEALTH = "system:health"
    SYSTEM_ADMIN = "system:admin"


@dataclass
class Role:
    name: str
    permissions: set[Permission] = field(default_factory=set)
    description: str = ""


# Built-in roles
ROLE_ADMIN = Role("admin", set(Permission), "Full system access")
ROLE_OPERATOR = Role(
    "operator",
    {
        Permission.EU_DEDUCT,
        Permission.EU_VIEW,
        Permission.PLUGIN_EXECUTE,
        Permission.FEDERATION_ROUTE,
        Permission.SYSTEM_HEALTH,
    },
    "Day-to-day operations",
)
ROLE_VIEWER = Role(
    "viewer",
    {
        Permission.EU_VIEW,
        Permission.SYSTEM_HEALTH,
    },
    "Read-only access",
)
ROLE_PLUGIN_DEV = Role(
    "plugin_dev",
    {
        Permission.PLUGIN_INSTALL,
        Permission.PLUGIN_REMOVE,
        Permission.PLUGIN_EXECUTE,
        Permission.EU_DEDUCT,
    },
    "Plugin development and deployment",
)


class AccessDeniedError(Exception):
    """Raised when a principal lacks required permission."""


@dataclass
class Principal:
    principal_id: str
    tenant_id: str
    roles: set[str] = field(default_factory=set)  # role names
    metadata: dict = field(default_factory=dict)


class RBACManager:
    """Thread-safe RBAC engine."""

    def __init__(self) -> None:
        self._roles: dict[str, Role] = {
            "admin": ROLE_ADMIN,
            "operator": ROLE_OPERATOR,
            "viewer": ROLE_VIEWER,
            "plugin_dev": ROLE_PLUGIN_DEV,
        }
        self._principals: dict[str, Principal] = {}
        self._lock = threading.Lock()

    def register_principal(
        self,
        principal_id: str,
        tenant_id: str,
        roles: list[str] | None = None,
    ) -> Principal:
        """Register a principal, or update its tenant/roles if it already exists (upsert).

        This is idempotent — calling register_principal() twice with the same
        principal_id updates the tenant and replaces the roles set.

        Args:
            principal_id: Unique identifier for the principal (e.g. "user:alice").
            tenant_id:    Tenant scope for this principal.
            roles:        Initial set of role names. Replaces existing roles on upsert.

        Returns:
            The created or updated Principal object.
        """
        with self._lock:
            if principal_id in self._principals:
                # Upsert: update tenant and roles
                existing = self._principals[principal_id]
                existing.tenant_id = tenant_id
                if roles is not None:
                    existing.roles = set(roles)
                return existing
            principal = Principal(
                principal_id=principal_id,
                tenant_id=tenant_id,
                roles=set(roles or []),
            )
            self._principals[principal_id] = principal
            return principal

    def add_role(self, principal_id: str, role_name: str) -> None:
        with self._lock:
            if principal_id not in self._principals:
                raise KeyError(f"Principal {principal_id!r} not found")
            if role_name not in self._roles:
                raise ValueError(f"Role {role_name!r} not defined")
            self._principals[principal_id].roles.add(role_name)

    def remove_role(self, principal_id: str, role_name: str) -> None:
        with self._lock:
            if principal_id not in self._principals:
                raise KeyError(f"Principal {principal_id!r} not found")
            self._principals[principal_id].roles.discard(role_name)

    def get_permissions(self, principal_id: str) -> set[Permission]:
        with self._lock:
            principal = self._principals.get(principal_id)
            if principal is None:
                return set()
            perms: set[Permission] = set()
            for role_name in principal.roles:
                role = self._roles.get(role_name)
                if role:
                    perms |= role.permissions
            return perms

    def check_permission(self, principal_id: str, permission: Permission) -> bool:
        return permission in self.get_permissions(principal_id)

    def require_permission(self, principal_id: str, permission: Permission) -> None:
        """Raise AccessDeniedError if principal lacks permission."""
        if not self.check_permission(principal_id, permission):
            raise AccessDeniedError(
                f"Principal {principal_id!r} lacks permission {permission.value!r}"
            )

    def define_role(
        self,
        name: str,
        permissions: set[Permission],
        description: str = "",
    ) -> Role:
        with self._lock:
            role = Role(name=name, permissions=permissions, description=description)
            self._roles[name] = role
            return role

    def list_principals(self, tenant_id: str | None = None) -> list[Principal]:
        with self._lock:
            principals = list(self._principals.values())
            if tenant_id:
                principals = [p for p in principals if p.tenant_id == tenant_id]
            return principals


_rbac_manager: RBACManager | None = None
_rbac_lock = threading.Lock()


def get_rbac_manager() -> RBACManager:
    """Get the singleton RBACManager instance.

    Uses DI container if available, otherwise falls back to global singleton.

    Returns:
        The RBACManager singleton instance
    """
    global _rbac_manager  # noqa: PLW0603

    # Try DI container first
    if HAS_DI_CONTAINER:
        try:
            container = DIContainer.get_instance()
            if container.is_registered(RBACManager):
                return container.resolve(RBACManager)
            # Register and return
            container.register_singleton(RBACManager, RBACManager)
            manager = container.resolve(RBACManager)
            _rbac_manager = manager  # Keep global reference for compatibility
            return manager
        except Exception:  # noqa: BLE001
            # Fall back to global singleton on error
            pass

    # Legacy global singleton implementation
    with _rbac_lock:
        if _rbac_manager is None:
            _rbac_manager = RBACManager()
        return _rbac_manager
