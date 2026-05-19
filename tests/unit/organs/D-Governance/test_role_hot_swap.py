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
# Test Role Hot Swap ≡ Test
# 内涵 ≝ {Test, Role, Hot, Swap}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestRoleHotSwap)}
# 功能 ⊢ {Test_Role, Role_Hot, Hot_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import time

from organs.D_Governance.organs.role_hot_swap import RoleHotSwap


class TestRoleRegistration:
    def test_register_role(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst", {"permissions": ["read"]})
        assert "analyst" in rhs.list_roles()

    def test_unregister_role(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst")
        assert rhs.unregister_role("analyst") is True
        assert rhs.unregister_role("analyst") is False

    def test_list_roles(self):
        rhs = RoleHotSwap()
        rhs.register_role("a")
        rhs.register_role("b")
        assert len(rhs.list_roles()) == 2


class TestBind:
    def test_bind_agent(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst")
        result = rhs.bind("agent-1", "analyst")
        assert result.success is True
        assert result.new_role == "analyst"

    def test_bind_unknown_role(self):
        rhs = RoleHotSwap()
        result = rhs.bind("agent-1", "nonexistent")
        assert result.success is False

    def test_rebind_swaps(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst")
        rhs.register_role("executor")
        rhs.bind("agent-1", "analyst")
        result = rhs.bind("agent-1", "executor")
        assert result.old_role == "analyst"
        assert result.new_role == "executor"


class TestGetRole:
    def test_get_role(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst")
        rhs.bind("agent-1", "analyst")
        assert rhs.get_role("agent-1") == "analyst"

    def test_get_role_unbound(self):
        rhs = RoleHotSwap()
        assert rhs.get_role("nobody") is None

    def test_expired_binding(self):
        rhs = RoleHotSwap()
        rhs.register_role("temp")
        rhs.bind("agent-1", "temp", ttl=0.01)
        time.sleep(0.02)
        assert rhs.get_role("agent-1") is None


class TestSwap:
    def test_atomic_swap(self):
        rhs = RoleHotSwap()
        rhs.register_role("a")
        rhs.register_role("b")
        rhs.bind("agent-1", "a")
        result = rhs.swap("agent-1", "b")
        assert result.success is True
        assert rhs.get_role("agent-1") == "b"


class TestUnbind:
    def test_unbind(self):
        rhs = RoleHotSwap()
        rhs.register_role("x")
        rhs.bind("agent-1", "x")
        result = rhs.unbind("agent-1")
        assert result.success is True
        assert rhs.get_role("agent-1") is None

    def test_unbind_unbound(self):
        rhs = RoleHotSwap()
        result = rhs.unbind("nobody")
        assert result.success is False


class TestAgentsByRole:
    def test_get_agents(self):
        rhs = RoleHotSwap()
        rhs.register_role("analyst")
        rhs.bind("a1", "analyst")
        rhs.bind("a2", "analyst")
        assert len(rhs.get_agents_by_role("analyst")) == 2


class TestHistory:
    def test_history_recorded(self):
        rhs = RoleHotSwap()
        rhs.register_role("x")
        rhs.bind("a1", "x")
        rhs.unbind("a1")
        history = rhs.get_history()
        assert len(history) == 2


class TestCleanup:
    def test_cleanup_expired(self):
        rhs = RoleHotSwap()
        rhs.register_role("temp")
        rhs.bind("a1", "temp", ttl=0.01)
        rhs.bind("a2", "temp", ttl=0.01)
        time.sleep(0.02)
        count = rhs.cleanup_expired()
        assert count == 2
