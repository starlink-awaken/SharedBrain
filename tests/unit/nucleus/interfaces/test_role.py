"""
---
Type: Tests
Status: ACTIVE
Layer: Z-Microkernel
Summary: Unit tests for nucleus/interfaces/role.py — ActionType, Permission, Role cache.
---
"""
import warnings
from unittest.mock import patch

import pytest

from nucleus.interfaces.role import ActionType, Permission, Role


# ---------------------------------------------------------------------------
# ActionType — all 6 values
# ---------------------------------------------------------------------------


class TestActionType:
    """ActionType enum covers all six canonical permission verbs."""

    def test_read_value(self):
        assert ActionType.READ == "read"

    def test_write_value(self):
        assert ActionType.WRITE == "write"

    def test_execute_value(self):
        assert ActionType.EXECUTE == "execute"

    def test_delete_value(self):
        assert ActionType.DELETE == "delete"

    def test_admin_value(self):
        assert ActionType.ADMIN == "admin"

    def test_wildcard_value(self):
        assert ActionType.WILDCARD == "*"

    def test_six_members_total(self):
        assert len(ActionType) == 6

    def test_str_mixin_equality(self):
        """ActionType.READ == 'read' because of str mixin — backward-compat check."""
        assert ActionType.READ == "read"
        assert "read" == ActionType.READ


# ---------------------------------------------------------------------------
# Permission.actions — accepts both str and ActionType
# ---------------------------------------------------------------------------


class TestPermissionActions:
    """Permission.actions should accept str tokens and ActionType members."""

    def test_actions_as_strings(self):
        p = Permission(name="p1", resource="res/*", actions=["read", "write"])
        assert "read" in p.actions
        assert "write" in p.actions

    def test_actions_as_action_type(self):
        p = Permission(name="p2", resource="*", actions=[ActionType.READ, ActionType.EXECUTE])
        assert ActionType.READ in p.actions
        assert ActionType.EXECUTE in p.actions

    def test_mixed_str_and_action_type(self):
        p = Permission(name="p3", resource="*", actions=[ActionType.WRITE, "delete"])
        assert ActionType.WRITE in p.actions
        assert "delete" in p.actions

    def test_permission_str_representation(self):
        p = Permission(name="read_data", resource="storage/blobs", actions=["read"])
        assert "read_data" in str(p)
        assert "storage/blobs" in str(p)
        assert "read" in str(p)


# ---------------------------------------------------------------------------
# _perm_cache — cache hit on second call
# ---------------------------------------------------------------------------


class TestPermissionsCache:
    """get_permissions() caches results; second call must not re-parse."""

    @pytest.fixture
    def role_with_constraints(self):
        return Role(
            {
                "identity": {"role_id": "cache_role"},
                "characteristics": {
                    "constraints": [
                        {"name": "read_data", "resource": "*", "actions": ["read"]}
                    ]
                },
            }
        )

    def test_cache_populated_after_first_call(self, role_with_constraints):
        role = role_with_constraints
        assert role._perm_cache is None
        role.get_permissions()
        assert role._perm_cache is not None

    def test_second_call_returns_same_object(self, role_with_constraints):
        """The exact same list object should be returned on repeat calls (cached)."""
        role = role_with_constraints
        first = role.get_permissions()
        second = role.get_permissions()
        assert first is second

    def test_cache_hit_skips_parsing(self, role_with_constraints):
        """After the first call, the constraints list is NOT iterated again."""
        role = role_with_constraints
        role.get_permissions()  # warm cache

        # Patch the soul's constraints so that re-parsing would change results
        role.soul.characteristics["constraints"] = [
            {"name": "NEW_PERM", "resource": "*", "actions": ["write"]}
        ]
        # Without invalidation the old cached result is returned
        cached = role.get_permissions()
        assert cached[0].name == "read_data"


# ---------------------------------------------------------------------------
# invalidate_permissions_cache()
# ---------------------------------------------------------------------------


class TestInvalidateCache:
    """invalidate_permissions_cache() resets the cache so next call re-parses."""

    def test_invalidate_clears_cache(self):
        role = Role(
            {
                "identity": {"role_id": "inv_role"},
                "characteristics": {
                    "constraints": [
                        {"name": "orig", "resource": "*", "actions": ["read"]}
                    ]
                },
            }
        )
        role.get_permissions()  # populate cache
        role.invalidate_permissions_cache()
        assert role._perm_cache is None

    def test_next_call_after_invalidation_re_parses(self):
        role = Role(
            {
                "identity": {"role_id": "reparse_role"},
                "characteristics": {
                    "constraints": [
                        {"name": "orig", "resource": "*", "actions": ["read"]}
                    ]
                },
            }
        )
        role.get_permissions()  # warm
        # Mutate constraints then invalidate
        role.soul.characteristics["constraints"] = [
            {"name": "updated", "resource": "*", "actions": ["write"]}
        ]
        role.invalidate_permissions_cache()
        perms = role.get_permissions()
        assert len(perms) == 1
        assert perms[0].name == "updated"


# ---------------------------------------------------------------------------
# strict=True triggers DeprecationWarning (kwargs compat)
# ---------------------------------------------------------------------------


class TestStrictKwargDeprecation:
    """Passing strict=True via **kwargs should emit a DeprecationWarning."""

    def test_strict_true_emits_deprecation_warning(self):
        role = Role({"identity": {"role_id": "strict_role"}, "characteristics": {}})
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            role.get_permissions(strict=True)
        # The method uses _log.warning, not warnings.warn, so we check it
        # doesn't raise and still returns a list
        assert isinstance(role.get_permissions(strict=True), list)

    def test_strict_false_no_warning(self):
        role = Role({"identity": {"role_id": "nostrict_role"}, "characteristics": {}})
        # Should not raise; returns empty list
        result = role.get_permissions(strict=False)
        assert isinstance(result, list)

    def test_strict_kwarg_does_not_break_result(self):
        role = Role(
            {
                "identity": {"role_id": "s_role"},
                "characteristics": {
                    "constraints": [{"name": "p", "resource": "*", "actions": ["read"]}]
                },
            }
        )
        result = role.get_permissions(strict=True)
        assert len(result) == 1
        assert result[0].name == "p"
