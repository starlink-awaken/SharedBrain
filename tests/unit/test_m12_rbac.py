from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M12 Rbac ≡ Test
# 内涵 ≝ {Test, M12, Rbac}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12Rbac)}
# 功能 ⊢ {Test_M12, M12_Rbac, Rbac_Init}
# =============================================================================

"""Tests for Workstream U: RBAC + Audit Logging (M12)."""


import json
import time

import pytest

from nucleus.Z_Spore.interfaces.audit_log import AuditEvent, AuditLog, get_audit_log
from nucleus.Z_Spore.interfaces.rbac import (
    ROLE_ADMIN,
    ROLE_OPERATOR,
    ROLE_PLUGIN_DEV,
    ROLE_VIEWER,
    AccessDeniedError,
    Permission,
    Principal,
    RBACManager,
    Role,
    get_rbac_manager,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def fresh_rbac() -> RBACManager:
    """Return a brand-new, isolated RBACManager for each test."""
    return RBACManager()


def fresh_audit(log_path=None) -> AuditLog:
    return AuditLog(log_path=log_path)


# ===========================================================================
# TestPermission
# ===========================================================================


class TestPermission:
    def test_permission_values_are_strings(self):
        for perm in Permission:
            assert isinstance(perm.value, str), f"{perm} value should be str"

    def test_all_permissions_unique(self):
        values = [p.value for p in Permission]
        assert len(values) == len(set(values)), "Permission values must be unique"

    def test_permission_enum_has_expected_members(self):
        expected = {
            "eu:deduct",
            "eu:reset",
            "eu:view",
            "plugin:install",
            "plugin:remove",
            "plugin:execute",
            "federation:connect",
            "federation:route",
            "tenant:create",
            "tenant:update",
            "system:health",
            "system:admin",
        }
        actual = {p.value for p in Permission}
        assert expected == actual


# ===========================================================================
# TestBuiltInRoles
# ===========================================================================


class TestBuiltInRoles:
    def test_admin_has_all_permissions(self):
        assert ROLE_ADMIN.permissions == set(Permission)

    def test_viewer_only_readonly(self):
        allowed = {Permission.EU_VIEW, Permission.SYSTEM_HEALTH}
        assert ROLE_VIEWER.permissions == allowed

    def test_operator_can_execute_plugins(self):
        assert Permission.PLUGIN_EXECUTE in ROLE_OPERATOR.permissions

    def test_operator_cannot_install_plugins(self):
        assert Permission.PLUGIN_INSTALL not in ROLE_OPERATOR.permissions

    def test_plugin_dev_has_install_and_remove(self):
        assert Permission.PLUGIN_INSTALL in ROLE_PLUGIN_DEV.permissions
        assert Permission.PLUGIN_REMOVE in ROLE_PLUGIN_DEV.permissions

    def test_viewer_cannot_deduct_eu(self):
        assert Permission.EU_DEDUCT not in ROLE_VIEWER.permissions

    def test_roles_have_descriptions(self):
        for role in (ROLE_ADMIN, ROLE_OPERATOR, ROLE_VIEWER, ROLE_PLUGIN_DEV):
            assert role.description, f"Role {role.name} should have a description"


# ===========================================================================
# TestRBACManager
# ===========================================================================


class TestRBACManager:
    def test_register_principal_success(self):
        mgr = fresh_rbac()
        p = mgr.register_principal("u1", "tenant-a")
        assert isinstance(p, Principal)
        assert p.principal_id == "u1"
        assert p.tenant_id == "tenant-a"

    def test_register_duplicate_upserts(self):
        """register_principal is now idempotent — duplicate calls update, not raise."""
        mgr = fresh_rbac()
        mgr.register_principal("u1", "tenant-a", roles=["viewer"])
        # Second call must NOT raise; it upserts tenant and roles
        p2 = mgr.register_principal("u1", "tenant-b", roles=["operator"])
        assert p2.tenant_id == "tenant-b"
        assert "operator" in p2.roles
        assert "viewer" not in p2.roles

    def test_add_role_grants_permissions(self):
        mgr = fresh_rbac()
        mgr.register_principal("u2", "tenant-a")
        mgr.add_role("u2", "viewer")
        assert mgr.check_permission("u2", Permission.EU_VIEW)
        assert mgr.check_permission("u2", Permission.SYSTEM_HEALTH)

    def test_remove_role_revokes_permissions(self):
        mgr = fresh_rbac()
        mgr.register_principal("u3", "tenant-a", roles=["viewer"])
        assert mgr.check_permission("u3", Permission.EU_VIEW)
        mgr.remove_role("u3", "viewer")
        assert not mgr.check_permission("u3", Permission.EU_VIEW)

    def test_check_permission_false_for_unknown_principal(self):
        mgr = fresh_rbac()
        assert not mgr.check_permission("ghost", Permission.EU_VIEW)

    def test_require_permission_raises_access_denied(self):
        mgr = fresh_rbac()
        mgr.register_principal("u4", "tenant-a", roles=["viewer"])
        with pytest.raises(AccessDeniedError):
            mgr.require_permission("u4", Permission.EU_DEDUCT)

    def test_require_permission_passes_when_allowed(self):
        mgr = fresh_rbac()
        mgr.register_principal("u5", "tenant-a", roles=["operator"])
        # Should not raise
        mgr.require_permission("u5", Permission.EU_DEDUCT)

    def test_define_custom_role(self):
        mgr = fresh_rbac()
        custom_perms = {Permission.EU_VIEW, Permission.SYSTEM_HEALTH}
        role = mgr.define_role("read_only_plus", custom_perms, "Custom RO role")
        assert isinstance(role, Role)
        assert role.name == "read_only_plus"
        assert role.permissions == custom_perms

        mgr.register_principal("u6", "tenant-a", roles=["read_only_plus"])
        assert mgr.check_permission("u6", Permission.EU_VIEW)
        assert not mgr.check_permission("u6", Permission.EU_DEDUCT)

    def test_list_principals_by_tenant(self):
        mgr = fresh_rbac()
        mgr.register_principal("u7", "tenant-a")
        mgr.register_principal("u8", "tenant-b")
        mgr.register_principal("u9", "tenant-a")

        ta = mgr.list_principals(tenant_id="tenant-a")
        assert len(ta) == 2
        assert all(p.tenant_id == "tenant-a" for p in ta)

        tb = mgr.list_principals(tenant_id="tenant-b")
        assert len(tb) == 1

    def test_list_principals_all(self):
        mgr = fresh_rbac()
        mgr.register_principal("u10", "tenant-a")
        mgr.register_principal("u11", "tenant-b")
        assert len(mgr.list_principals()) == 2

    def test_add_role_unknown_principal_raises(self):
        mgr = fresh_rbac()
        with pytest.raises(KeyError):
            mgr.add_role("nobody", "viewer")

    def test_add_unknown_role_raises(self):
        mgr = fresh_rbac()
        mgr.register_principal("u12", "tenant-a")
        with pytest.raises(ValueError, match="not defined"):
            mgr.add_role("u12", "nonexistent_role")

    def test_get_rbac_manager_singleton(self):
        mgr1 = get_rbac_manager()
        mgr2 = get_rbac_manager()
        assert mgr1 is mgr2

    def test_admin_role_grants_all_permissions(self):
        mgr = fresh_rbac()
        mgr.register_principal("admin_user", "tenant-a", roles=["admin"])
        for perm in Permission:
            assert mgr.check_permission("admin_user", perm), f"admin missing {perm}"

    def test_multiple_roles_union_permissions(self):
        mgr = fresh_rbac()
        mgr.register_principal("multi", "tenant-a", roles=["viewer", "plugin_dev"])
        # viewer: EU_VIEW, SYSTEM_HEALTH
        # plugin_dev: PLUGIN_INSTALL, PLUGIN_REMOVE, PLUGIN_EXECUTE, EU_DEDUCT
        assert mgr.check_permission("multi", Permission.EU_VIEW)
        assert mgr.check_permission("multi", Permission.PLUGIN_INSTALL)
        assert mgr.check_permission("multi", Permission.EU_DEDUCT)
        # neither role has FEDERATION_CONNECT
        assert not mgr.check_permission("multi", Permission.FEDERATION_CONNECT)

    # ------------------------------------------------------------------
    # Upsert-specific tests (Fix 1)
    # ------------------------------------------------------------------

    def test_rbac_register_principal_upsert(self):
        """Calling register_principal twice with the same ID updates roles; no exception."""
        mgr = fresh_rbac()
        p1 = mgr.register_principal("user:alice", "tenant-x", roles=["viewer"])
        assert p1.tenant_id == "tenant-x"
        assert "viewer" in p1.roles

        # Second call — upsert
        p2 = mgr.register_principal("user:alice", "tenant-y", roles=["operator"])
        assert p2 is p1, "upsert must return the same Principal object"
        assert p2.tenant_id == "tenant-y"
        assert "operator" in p2.roles
        assert "viewer" not in p2.roles, "roles should be replaced, not merged"

        # Singleton in the manager
        listed = mgr.list_principals()
        assert len(listed) == 1

    def test_rbac_register_principal_new(self):
        """Normal (first-time) registration still works correctly."""
        mgr = fresh_rbac()
        p = mgr.register_principal("user:bob", "tenant-z", roles=["plugin_dev"])
        assert p.principal_id == "user:bob"
        assert p.tenant_id == "tenant-z"
        assert "plugin_dev" in p.roles
        assert mgr.check_permission("user:bob", Permission.PLUGIN_INSTALL)


# ===========================================================================
# TestAuditLog
# ===========================================================================


class TestAuditLog:
    def test_record_creates_event(self):
        log = fresh_audit()
        evt = log.record("u1", "tenant-a", "eu:deduct", "tenant:acme", "allow")
        assert isinstance(evt, AuditEvent)
        assert evt.principal_id == "u1"
        assert evt.tenant_id == "tenant-a"
        assert evt.action == "eu:deduct"
        assert evt.resource == "tenant:acme"
        assert evt.outcome == "allow"
        assert evt.event_id.startswith("audit-")

    def test_query_by_principal(self):
        log = fresh_audit()
        log.record("alice", "t1", "eu:deduct", "tenant:t1", "allow")
        log.record("bob", "t1", "eu:view", "tenant:t1", "allow")
        log.record("alice", "t1", "plugin:install", "plugin:foo", "deny")

        results = log.query(principal_id="alice")
        assert len(results) == 2
        assert all(e.principal_id == "alice" for e in results)

    def test_query_by_outcome(self):
        log = fresh_audit()
        log.record("u1", "t1", "eu:deduct", "res", "allow")
        log.record("u2", "t1", "eu:deduct", "res", "deny")
        log.record("u3", "t1", "eu:deduct", "res", "deny")

        denied = log.query(outcome="deny")
        assert len(denied) == 2
        assert all(e.outcome == "deny" for e in denied)

    def test_query_by_tenant(self):
        log = fresh_audit()
        log.record("u1", "tenant-a", "eu:view", "res", "allow")
        log.record("u2", "tenant-b", "eu:view", "res", "allow")
        log.record("u3", "tenant-a", "eu:view", "res", "allow")

        results = log.query(tenant_id="tenant-a")
        assert len(results) == 2

    def test_query_limit(self):
        log = fresh_audit()
        for _i in range(20):
            log.record("u1", "t1", "eu:view", "res", "allow")
        results = log.query(limit=5)
        assert len(results) == 5

    def test_query_since(self):
        log = fresh_audit()
        before = time.time() - 1
        log.record("u1", "t1", "eu:view", "res", "allow")
        after = time.time() + 1
        log.record("u2", "t1", "eu:view", "res", "allow")

        # Only events from 'after' onwards — should be 0
        results = log.query(since=after)
        assert len(results) == 0

        # Events since 'before' — should be 2
        results = log.query(since=before)
        assert len(results) == 2

    def test_file_persistence(self, tmp_path):
        log_file = tmp_path / "audit.jsonl"
        log = AuditLog(log_path=log_file)
        log.record("u1", "t1", "eu:deduct", "res", "allow", metadata={"amount": 5.0})
        log.record("u2", "t1", "plugin:install", "plugin:x", "deny")

        assert log_file.exists()
        lines = log_file.read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) == 2

        first = json.loads(lines[0])
        assert first["principal_id"] == "u1"
        assert first["action"] == "eu:deduct"
        assert first["metadata"]["amount"] == 5.0

    def test_count(self):
        log = fresh_audit()
        assert log.count() == 0
        log.record("u1", "t1", "eu:view", "res", "allow")
        log.record("u2", "t1", "eu:view", "res", "allow")
        assert log.count() == 2

    def test_get_audit_log_singleton(self):
        log1 = get_audit_log()
        log2 = get_audit_log()
        assert log1 is log2

    def test_event_to_json_roundtrip(self):
        log = fresh_audit()
        evt = log.record("u1", "t1", "eu:deduct", "tenant:t1", "allow", {"k": "v"})
        data = json.loads(evt.to_json())
        assert data["principal_id"] == "u1"
        assert data["action"] == "eu:deduct"
        assert data["metadata"] == {"k": "v"}

    def test_metadata_stored_on_event(self):
        log = fresh_audit()
        evt = log.record("u1", "t1", "eu:deduct", "res", "allow", metadata={"eu": 3.5})
        assert evt.metadata == {"eu": 3.5}

    def test_max_memory_eviction(self):
        log = AuditLog(max_memory=5)
        for _i in range(10):
            log.record("u1", "t1", "eu:view", "res", "allow")
        # deque evicts oldest — only 5 remain
        assert log.count() == 5
