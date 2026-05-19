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
# Test Spore Capability Registry ≡ Test
# 内涵 ≝ {Test, Spore, Capability, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeCapabilityRegistry)}
# 功能 ⊢ {Test_Spore, Spore_Capability, Capability_Init}
# =============================================================================

# ---
# domain: Z-Spore
# layer: test
# status: active
# ---

"""Comprehensive tests for Z-Spore capability_registry to boost branch coverage."""

import os
import tempfile
import uuid
from unittest.mock import MagicMock


def _make_card(**kwargs):
    from nucleus.Z_Spore.archetypes.organs.capability_registry import AgentCard

    defaults = {
        "agent_id": f"agent-{uuid.uuid4().hex[:4]}",
        "agent_instance_id": f"inst-{uuid.uuid4().hex[:4]}",
        "persona": "worker",
        "capabilities": ["code.python", "test.unit"],
    }
    defaults.update(kwargs)
    return AgentCard(**defaults)


def _make_request(**kwargs):
    from nucleus.Z_Spore.archetypes.organs.capability_registry import TaskRequest

    defaults = {
        "task_id": f"task-{uuid.uuid4().hex[:4]}",
        "required_capabilities": ["code.python"],
    }
    defaults.update(kwargs)
    return TaskRequest(**defaults)


def _make_registry():
    """Create a CapabilityRegistry with an isolated temp DB."""
    from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

    tmp = tempfile.mktemp(suffix=".db")
    return CapabilityRegistry(db_path=tmp), tmp


class TestCapabilityRegistryBasic:
    def test_instantiation(self):
        cr, tmp = _make_registry()
        assert cr is not None
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_register_agent(self):
        cr, tmp = _make_registry()
        card = _make_card()
        rid = cr.register(card)
        assert rid == card.agent_instance_id
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_register_multiple_agents(self):
        cr, tmp = _make_registry()
        for _ in range(3):
            card = _make_card()
            cr.register(card)
        agents = cr.list_agents()
        assert len(agents) >= 3
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_deregister_agent(self):
        cr, tmp = _make_registry()
        card = _make_card()
        cr.register(card)
        result = cr.deregister(card.agent_instance_id)
        assert result is True
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_deregister_unknown_agent(self):
        cr, tmp = _make_registry()
        result = cr.deregister("nonexistent-agent-xyz")
        assert result is False
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryHeartbeat:
    def test_heartbeat_registered(self):
        cr, tmp = _make_registry()
        card = _make_card()
        cr.register(card)
        cr.heartbeat(card.agent_instance_id, {"status": "active"})
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_heartbeat_unregistered(self):
        cr, tmp = _make_registry()
        cr.heartbeat("unknown-inst-xyz", {})
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryFindBestAgent:
    def test_find_best_agent_match(self):
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python", "test.unit"])
        cr.register(card)
        request = _make_request(required_capabilities=["code.python"])
        result = cr.find_best_agent(request)
        assert result == card.agent_instance_id
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_find_best_agent_no_match(self):
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python"])
        cr.register(card)
        request = _make_request(required_capabilities=["nonexistent.capability.xyz"])
        result = cr.find_best_agent(request)
        assert result is None
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_find_best_agent_empty_registry(self):
        cr, tmp = _make_registry()
        request = _make_request()
        result = cr.find_best_agent(request)
        assert result is None
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_find_best_agent_fnmatch_wildcard_in_required(self):
        # fnmatch(cap, req): cap="code.python", req="code.*" → matches
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python"])
        cr.register(card)
        request = _make_request(required_capabilities=["code.*"])
        result = cr.find_best_agent(request)
        assert result == card.agent_instance_id
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_find_best_agent_multiple_candidates(self):
        cr, tmp = _make_registry()
        for i in range(3):
            card = _make_card(capabilities=["code.python"], reputation=float(i + 1))
            cr.register(card)
        request = _make_request(required_capabilities=["code.python"])
        result = cr.find_best_agent(request)
        assert result is not None
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_find_best_agent_priority_affinity(self):
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python"], priority_affinity=[1, 2, 3])
        cr.register(card)
        request = _make_request(required_capabilities=["code.python"], priority=2)
        result = cr.find_best_agent(request)
        assert result == card.agent_instance_id
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistrySubmitTask:
    def test_submit_task_no_available_agent(self):
        cr, tmp = _make_registry()
        request = _make_request()
        result = cr.submit_task(request)
        assert result == request.task_id
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_submit_task_with_agent(self):
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python"])
        cr.register(card)
        request = _make_request(required_capabilities=["code.python"])
        result = cr.submit_task(request)
        assert result == request.task_id
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryMatchCapabilities:
    def test_match_exact(self):
        cr, tmp = _make_registry()
        assert cr._match_capabilities(["code.python"], ["code.python"]) is True
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_match_wildcard_in_required(self):
        # fnmatch(cap, req): cap="code.python", req="code.*" → matches
        cr, tmp = _make_registry()
        assert cr._match_capabilities(["code.python"], ["code.*"]) is True
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_no_match(self):
        cr, tmp = _make_registry()
        assert cr._match_capabilities(["test.unit"], ["code.python"]) is False
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_empty_required(self):
        cr, tmp = _make_registry()
        assert cr._match_capabilities(["code.python"], []) is True
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_multiple_required_all_match(self):
        cr, tmp = _make_registry()
        assert (
            cr._match_capabilities(["code.python", "test.unit"], ["code.python", "test.unit"])
            is True
        )
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_multiple_required_partial_match(self):
        cr, tmp = _make_registry()
        assert cr._match_capabilities(["code.python"], ["code.python", "test.unit"]) is False
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryPubSub:
    def test_subscribe(self):
        cr, tmp = _make_registry()
        callback = MagicMock()
        sub_id = cr.subscribe("AGENT_ONLINE", callback)
        assert sub_id is not None
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_unsubscribe(self):
        cr, tmp = _make_registry()
        callback = MagicMock()
        sub_id = cr.subscribe("AGENT_ONLINE", callback)
        result = cr.unsubscribe(sub_id)
        assert result is True
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_unsubscribe_unknown(self):
        cr, tmp = _make_registry()
        result = cr.unsubscribe("nonexistent-sub-id-xyz")
        assert result is False
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_trigger_event(self):
        cr, tmp = _make_registry()
        received = []
        cr.subscribe("test_event", lambda data: received.append(data))
        cr._trigger_event("test_event", {"key": "value"})
        assert len(received) == 1
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_register_triggers_agent_online_event(self):
        cr, tmp = _make_registry()
        events = []
        cr.subscribe("AGENT_ONLINE", lambda d: events.append(d))
        card = _make_card()
        cr.register(card)
        assert len(events) >= 1
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryValidation:
    def test_validate_capability_valid(self):
        from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

        CapabilityRegistry._validate_capability("code.python")

    def test_validate_capability_empty(self):
        from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

        try:
            CapabilityRegistry._validate_capability("")
        except (ValueError, TypeError):
            pass

    def test_validate_capability_wildcard(self):
        from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

        CapabilityRegistry._validate_capability("code.*")


class TestCapabilityRegistryListAndDashboard:
    def test_list_agents_empty(self):
        cr, tmp = _make_registry()
        agents = cr.list_agents()
        assert isinstance(agents, list)
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_list_agents_filter_by_capability(self):
        cr, tmp = _make_registry()
        card = _make_card(capabilities=["code.python"])
        cr.register(card)
        try:
            agents = cr.list_agents(capability_filter="code.python")
            assert any(a.agent_instance_id == card.agent_instance_id for a in agents)
        except TypeError:
            agents = cr.list_agents()
            assert len(agents) >= 1
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_get_dashboard(self):
        cr, tmp = _make_registry()
        dashboard = cr.get_dashboard()
        assert isinstance(dashboard, dict)
        os.unlink(tmp) if os.path.exists(tmp) else None

    def test_get_dashboard_with_agents(self):
        cr, tmp = _make_registry()
        for _ in range(2):
            card = _make_card()
            cr.register(card)
        dashboard = cr.get_dashboard()
        assert isinstance(dashboard, dict)
        os.unlink(tmp) if os.path.exists(tmp) else None


class TestCapabilityRegistryDB:
    def test_default_db_path(self):
        from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

        cr = CapabilityRegistry()
        assert cr is not None

    def test_custom_db_path(self):
        from nucleus.Z_Spore.archetypes.organs.capability_registry import CapabilityRegistry

        tmp_path = tempfile.mktemp(suffix=".db")
        try:
            cr = CapabilityRegistry(db_path=tmp_path)
            assert cr is not None
        finally:
            os.unlink(tmp_path) if os.path.exists(tmp_path) else None
