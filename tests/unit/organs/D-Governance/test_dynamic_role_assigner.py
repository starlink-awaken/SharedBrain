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
# Test Dynamic Role Assigner ≡ Test
# 内涵 ≝ {Test, Dynamic, Role, Assigner}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestDynamicRoleAssigner)}
# 功能 ⊢ {Test_Dynamic, Dynamic_Role, Role_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for DynamicRoleAssigner — role assignment lifecycle."""

import time
from pathlib import Path

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

try:
    from organs.D_Governance.organs.dynamic_role_assigner import (
        DynamicRoleAssigner,
        RoleAssignment,
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(not _HAS_MODULE, reason="dynamic_role_assigner not importable")


@pytest.fixture
def assigner() -> DynamicRoleAssigner:
    return DynamicRoleAssigner()


class TestAssignRole:
    def test_basic_assign(self, assigner: DynamicRoleAssigner) -> None:
        a = assigner.assign_role("agent-1", "reviewer")
        assert isinstance(a, RoleAssignment)
        assert a.agent_id == "agent-1"
        assert a.role_id == "reviewer"
        assert a.scope == "global"
        assert a.expires_at is None

    def test_assign_with_scope(self, assigner: DynamicRoleAssigner) -> None:
        a = assigner.assign_role("agent-1", "admin", scope="project-x")
        assert a.scope == "project-x"

    def test_assign_with_duration(self, assigner: DynamicRoleAssigner) -> None:
        a = assigner.assign_role("agent-1", "temp", duration_seconds=60)
        assert a.expires_at is not None
        assert a.expires_at > a.assigned_at

    def test_assign_replaces_existing(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "reviewer")
        assigner.assign_role("agent-1", "reviewer")
        assert len(assigner.list_assignments()) == 1


class TestRevokeRole:
    def test_revoke_removes(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "reviewer")
        assigner.revoke_role("agent-1", "reviewer")
        assert not assigner.has_role("agent-1", "reviewer")

    def test_revoke_nonexistent_is_noop(self, assigner: DynamicRoleAssigner) -> None:
        assigner.revoke_role("agent-1", "reviewer")  # no error


class TestGetRoles:
    def test_returns_current_roles(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "reviewer")
        assigner.assign_role("agent-1", "admin")
        roles = assigner.get_roles("agent-1")
        assert sorted(roles) == ["admin", "reviewer"]

    def test_excludes_expired(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "temp", duration_seconds=0.001)
        time.sleep(0.01)
        assert assigner.get_roles("agent-1") == []


class TestGetAgentsWithRole:
    def test_returns_agents(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "reviewer")
        assigner.assign_role("agent-2", "reviewer")
        agents = assigner.get_agents_with_role("reviewer")
        assert sorted(agents) == ["agent-1", "agent-2"]


class TestHasRole:
    def test_true_when_assigned(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "admin")
        assert assigner.has_role("agent-1", "admin")

    def test_false_when_not_assigned(self, assigner: DynamicRoleAssigner) -> None:
        assert not assigner.has_role("agent-1", "admin")


class TestGcExpired:
    def test_removes_expired(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "temp", duration_seconds=0.001)
        assigner.assign_role("agent-1", "perm")
        time.sleep(0.01)
        removed = assigner.gc_expired()
        assert removed == 1
        assert len(assigner.list_assignments()) == 1


class TestRoleStats:
    def test_stats_structure(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "reviewer")
        assigner.assign_role("agent-2", "reviewer")
        assigner.assign_role("agent-1", "admin")
        stats = assigner.get_role_stats()
        assert stats["total_assignments"] == 3
        assert stats["assignments_per_role"]["reviewer"] == 2
        assert stats["assignments_per_role"]["admin"] == 1


class TestListAssignments:
    def test_returns_all_active(self, assigner: DynamicRoleAssigner) -> None:
        assigner.assign_role("agent-1", "a")
        assigner.assign_role("agent-2", "b")
        lst = assigner.list_assignments()
        assert len(lst) == 2
        assert all(isinstance(a, RoleAssignment) for a in lst)
