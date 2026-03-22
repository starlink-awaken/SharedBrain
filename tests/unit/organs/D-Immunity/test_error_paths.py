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
# Test Error Paths ≡ Test
# 内涵 ≝ {Test, Error, Paths}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestErrorPaths)}
# 功能 ⊢ {Test_Error, Error_Paths, Paths_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: D-Immunity
Authority: AGENTS.md
Summary: 'Error-path tests: AuditLedger, RBAC, ImmunityGuard, SecurityManager, PermissionChecker'
---
Error-path and edge-case tests for the D-Immunity domain.

Covers:
- AuditLedger.verify_integrity on empty and populated ledgers
- RBAC is_allowed with unknown roles, resources, actions
- ImmunityGuard.check_permission fail-closed semantics
- ImmunityGuard deny on sacred path violations
- SecurityManager.check_permission error-path handling
- PermissionChecker / RolePermissionManager graceful fallback
"""

import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.audit_ledger import AuditLedger
from organs.D_Immunity.organs.immunity_guard import ImmunityGuard
from organs.D_Immunity.organs.permission_checker import RolePermissionManager
from organs.D_Immunity.organs.rbac import default_policy, is_allowed
from organs.D_Immunity.organs.security_manager import SecurityManager

# ── Fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture()
def tmp_db(tmp_path):
    """Return path string for a fresh temporary SQLite database."""
    return str(tmp_path / "test_immunity.db")


# =============================================================================
# Part A: AuditLedger error paths
# =============================================================================


class TestAuditLedgerErrorPaths:
    """Edge cases for organs/D-Immunity/organs/audit_ledger.py."""

    def test_verify_integrity_empty_ledger_is_valid(self, tmp_db):
        """verify_integrity on an empty ledger must report no violations."""
        ledger = AuditLedger(tmp_db)
        ok, violations = ledger.verify_integrity()
        assert ok is True
        assert violations == []

    def test_verify_integrity_after_single_log_is_valid(self, tmp_db):
        """Ledger with one entry should have intact chain."""
        ledger = AuditLedger(tmp_db)
        ledger.log_action(
            actor="test_agent",
            action="read",
            resource="/memory/data",
            result="ok",
        )
        ok, violations = ledger.verify_integrity()
        assert ok is True
        assert violations == []

    def test_verify_integrity_after_multiple_entries_stays_valid(self, tmp_db):
        """Chained hash must remain valid across multiple log entries."""
        ledger = AuditLedger(tmp_db)
        for i in range(5):
            ledger.log_action(
                actor=f"agent_{i}",
                action="write",
                resource=f"/workspace/item_{i}",
                result="ok",
            )
        ok, violations = ledger.verify_integrity()
        assert ok is True
        assert violations == []

    def test_log_action_does_not_raise(self, tmp_db):
        """log_action must execute without raising exceptions."""
        ledger = AuditLedger(tmp_db)
        try:
            ledger.log_action(
                actor="agent_x",
                action="execute",
                resource="/workspace/script.py",
                result="ok",
            )
        except Exception as exc:  # noqa: BLE001
            pytest.fail(f"log_action raised unexpectedly: {exc}")


# =============================================================================
# Part B: RBAC error paths
# =============================================================================


class TestRBACErrorPaths:
    """Edge cases for organs/D-Immunity/organs/rbac.py."""

    def test_is_allowed_unknown_role_denied(self):
        """is_allowed must deny access for a completely unknown role."""
        decision = is_allowed("ghost_role", "file", "read")
        assert decision.allowed is False
        assert "unknown_role" in decision.reason

    def test_is_allowed_unknown_resource_denied(self):
        """is_allowed must deny access for an unknown resource."""
        decision = is_allowed("admin", "nuclear_launch_codes", "execute")
        assert decision.allowed is False

    def test_is_allowed_unknown_action_denied(self):
        """is_allowed must deny access for an unknown action."""
        decision = is_allowed("admin", "file", "nuke_from_orbit")
        assert decision.allowed is False

    def test_is_allowed_empty_strings_denied(self):
        """Empty-string role/resource/action must be denied gracefully."""
        decision = is_allowed("", "", "")
        assert decision.allowed is False

    def test_is_allowed_whitespace_strings_denied(self):
        """Whitespace-only inputs must be denied gracefully."""
        decision = is_allowed("  ", "  ", "  ")
        assert decision.allowed is False

    def test_is_allowed_admin_has_full_access(self):
        """Admin role should have access to all resources and actions."""
        decision = is_allowed("admin", "file", "delete")
        assert decision.allowed is True

    def test_is_allowed_reviewer_cannot_write(self):
        """Reviewer role must not have write access to files."""
        decision = is_allowed("reviewer", "file", "write")
        assert decision.allowed is False

    def test_default_policy_returns_all_roles(self):
        """default_policy must include admin, developer, reviewer, executor."""
        policy = default_policy()
        assert "admin" in policy
        assert "developer" in policy
        assert "reviewer" in policy
        assert "executor" in policy


# =============================================================================
# Part C: ImmunityGuard error paths
# =============================================================================


class TestImmunityGuardErrorPaths:
    """Error-path tests for organs/D-Immunity/organs/immunity_guard.py."""

    def test_immunity_guard_init_with_memory_db(self):
        """ImmunityGuard with ':memory:' must initialise without file I/O."""
        guard = ImmunityGuard(":memory:")
        assert guard is not None

    def test_check_permission_returns_bool(self, tmp_db):
        """check_permission must return bool (True or False), never raise."""
        guard = ImmunityGuard(tmp_db)
        result = guard.check_permission("unknown_agent", "read", "/memory/data")
        assert isinstance(result, bool)

    def test_check_permission_denies_sacred_path_write(self, tmp_db):
        """Writing to a Z-Spore/dna/ path must always be denied."""
        guard = ImmunityGuard(tmp_db)
        # Z-Spore/dna/ is in SACRED_PATHS
        result = guard.check_permission("admin", "write", "/Z-Spore/dna/some_gene.py")
        assert result is False

    def test_check_permission_denies_genome_path_delete(self, tmp_db):
        """Deleting a Z-Core/L0-Genome path must always be denied."""
        guard = ImmunityGuard(tmp_db)
        result = guard.check_permission("admin", "delete", "/Z-Core/L0-Genome/critical.py")
        assert result is False

    def test_check_permission_does_not_raise_on_repeated_calls(self, tmp_db):
        """Repeated check_permission calls must not leak state or raise."""
        guard = ImmunityGuard(tmp_db)
        for _ in range(10):
            result = guard.check_permission("developer", "read", "/workspace/data")
            assert isinstance(result, bool)

    def test_check_permission_handles_empty_inputs(self, tmp_db):
        """check_permission with empty strings must return bool, not raise."""
        guard = ImmunityGuard(tmp_db)
        try:
            result = guard.check_permission("", "", "")
            assert isinstance(result, bool)
        except Exception as exc:  # noqa: BLE001
            pytest.fail(f"check_permission raised on empty inputs: {exc}")


# =============================================================================
# Part D: SecurityManager error paths
# =============================================================================


class TestSecurityManagerErrorPaths:
    """Edge cases for organs/D-Immunity/organs/security_manager.py."""

    def test_security_manager_init_no_args(self):
        """SecurityManager must initialise cleanly with no arguments."""
        mgr = SecurityManager()
        assert mgr is not None

    def test_check_permission_with_valid_context_returns_bool(self):
        """check_permission with valid args must return bool."""
        mgr = SecurityManager()
        # check_permission(agent_id, resource, action, raise_on_deny=False)
        result = mgr.check_permission(
            "test_agent", "/workspace/file.py", "read", raise_on_deny=False
        )
        assert isinstance(result, bool)

    def test_check_permission_unknown_agent_returns_bool(self):
        """check_permission for unknown agent must return bool, not raise."""
        mgr = SecurityManager()
        result = mgr.check_permission(
            "xXx_no_such_agent_xXx", "/critical/system", "nuke", raise_on_deny=False
        )
        assert isinstance(result, bool)

    def test_filter_sensitive_info_masks_password(self):
        """filter_sensitive_info must redact password values."""
        mgr = SecurityManager()
        original = "password=super_secret_123"
        filtered = mgr.filter_sensitive_info(original)
        assert "super_secret_123" not in str(filtered)

    def test_filter_sensitive_info_masks_api_key(self):
        """filter_sensitive_info must redact api_key values."""
        mgr = SecurityManager()
        original = "api_key=sk-abc123"
        filtered = mgr.filter_sensitive_info(original)
        assert "sk-abc123" not in str(filtered)


# =============================================================================
# Part E: RolePermissionManager error paths
# =============================================================================


class TestRolePermissionManagerErrorPaths:
    """Edge cases for organs/D-Immunity/organs/permission_checker.py."""

    def test_get_policy_missing_role_returns_none(self, tmp_db):
        """get_policy for non-existent role must return None, not raise."""
        mgr = RolePermissionManager(tmp_db)
        result = mgr.get_policy("non_existent_role_xyz")
        assert result is None

    def test_check_permission_unknown_role_denied(self, tmp_db):
        """check_permission for unknown role must return False."""
        mgr = RolePermissionManager(tmp_db)
        allowed = mgr.check_permission("unknown_role_abc", "write", "/sensitive/data")
        assert allowed is False

    def test_check_permission_repeated_calls_stable(self, tmp_db):
        """Repeated check_permission calls must not raise or change state."""
        mgr = RolePermissionManager(tmp_db)
        for _ in range(5):
            result = mgr.check_permission("no_such_role", "read", "/file")
            assert isinstance(result, bool)
