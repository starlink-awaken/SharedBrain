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
# Test E2e Mode Scenarios ≡ Test
# 内涵 ≝ {Test, E2e, Mode, Scenarios}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2eModeScenarios)}
# 功能 ⊢ {Test_E2e, E2e_Mode, Mode_Init}
# =============================================================================

# ---
# domain: integration
# layer: test
# status: active
# ---
"""
E2E verification tests for B-OS three modes + Digital Twin flow.

Goal: import and run REAL code paths; failures reveal actual blockages.

Run::

    python3 -m pytest tests/integration/test_e2e_mode_scenarios.py -v \
        --timeout=60 --tb=long --override-ini="addopts="
"""


import importlib
import json
import os
import time
from typing import Any
from unittest.mock import MagicMock

import pytest

from tests.integration.bootstrap import ensure_project_root_on_sys_path

_REPO = ensure_project_root_on_sys_path()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _import(dotted: str) -> Any:
    """Import a module by dotted path, letting ImportError propagate."""
    return importlib.import_module(dotted)


# =========================================================================
# Scenario 1: Possession Mode (附身模式)
# =========================================================================


class TestPossessionMode:
    """Full chain: Init → Possess → MCP Tool Registration → Tool Call → Unpossess."""

    # -- fixtures --------------------------------------------------------

    @pytest.fixture()
    def possession_mod(self):
        return _import("organs.D_Gateway.organs.possession_manager")

    @pytest.fixture()
    def interfaces_mod(self):
        return _import("nucleus.Z_Spore.interfaces.possession")

    @pytest.fixture()
    def mcp_mod(self):
        return _import("organs.D_Gateway.organs.mcp_server")

    @pytest.fixture()
    def fresh_pm(self, possession_mod):
        """Return a fresh PossessionManager and clean up env afterwards."""
        pm = possession_mod.PossessionManager()
        yield pm
        # cleanup: force exit any lingering session
        try:
            sess = pm.get_current_session()
            if sess and sess.is_active:
                pm.exit_possession(sess.session_id)
        except (AttributeError, KeyError, RuntimeError):
            pass
        for k in ("BOS_ROLE_ID", "BOS_ROLE_CONTEXT"):
            os.environ.pop(k, None)

    # -- soul data helper ------------------------------------------------

    @staticmethod
    def _soul(role_id: str = "analyst", persona: str = "Senior Analyst") -> dict:
        return {
            "identity": {
                "role_id": role_id,
                "persona": persona,
                "capabilities": ["sql_query", "visualization"],
                "ttl": 300,
            },
            "constraints": ["read_only"],
        }

    # -- tests -----------------------------------------------------------

    def test_possession_enter_exit(self, fresh_pm, interfaces_mod):
        """PossessionManager can enter and exit possession state."""
        PossessionState = interfaces_mod.PossessionState

        assert not fresh_pm.is_possessed()

        session = fresh_pm.enter_possession(self._soul())
        assert session is not None
        assert session.state == PossessionState.POSSESSED
        assert fresh_pm.is_possessed()

        fresh_pm.exit_possession(session.session_id)
        assert not fresh_pm.is_possessed()

    def test_mcp_server_tool_registration(self, mcp_mod):
        """MCPServerManager can be instantiated; handler has dispatcher."""
        mgr = mcp_mod.MCPServerManager()
        assert mgr is not None
        # The handler class should exist and have a dispatcher attribute
        handler_cls = getattr(mgr, "_handler_class", None)
        assert handler_cls is not None, (
            "MCPServerManager._handler_class missing — tool dispatcher not wired"
        )

    def test_mcp_tool_call_ping(self, mcp_mod):
        """MCP _tool_ping returns valid pong response."""
        handler_cls = getattr(mcp_mod.MCPServerManager, "_handler_class", None) or getattr(
            mcp_mod, "_MCPRequestHandler", None
        )
        assert handler_cls is not None, "Cannot locate _MCPRequestHandler"

        # _tool_ping is a staticmethod / classmethod / instance method on the handler
        ping_fn = getattr(handler_cls, "_tool_ping", None)
        if ping_fn is None:
            pytest.skip("_tool_ping not directly accessible on handler class")

        result = ping_fn(None, {}) if callable(ping_fn) else ping_fn({})
        assert isinstance(result, dict)
        assert result.get("pong") is True

    def test_possession_soul_context_propagation(self, fresh_pm):
        """Soul context propagates to environment after possession."""
        session = fresh_pm.enter_possession(self._soul("engineer", "Builder"))

        assert os.environ.get("BOS_ROLE_ID") == "engineer"

        ctx_raw = os.environ.get("BOS_ROLE_CONTEXT", "")
        assert ctx_raw, "BOS_ROLE_CONTEXT not set"
        ctx = json.loads(ctx_raw)
        assert ctx["role_id"] == "engineer"

        fresh_pm.exit_possession(session.session_id)
        assert "BOS_ROLE_ID" not in os.environ

    def test_role_switching(self, fresh_pm, interfaces_mod):
        """Can switch between roles via unpossess → possess."""
        PossessionState = interfaces_mod.PossessionState

        # Role A
        s_a = fresh_pm.enter_possession(self._soul("analyst", "Analyst"))
        assert s_a.role_id == "analyst"
        assert s_a.state == PossessionState.POSSESSED
        fresh_pm.exit_possession(s_a.session_id)

        # Role B
        s_b = fresh_pm.enter_possession(self._soul("coder", "Coder"))
        assert s_b.role_id == "coder"
        assert s_b.state == PossessionState.POSSESSED
        fresh_pm.exit_possession(s_b.session_id)

    def test_possession_heartbeat_refreshes_ttl(self, fresh_pm):
        """Heartbeat updates last_heartbeat timestamp."""
        session = fresh_pm.enter_possession(self._soul())
        old_hb = session.last_heartbeat

        time.sleep(0.05)
        fresh_pm.heartbeat(session.session_id)

        refreshed = fresh_pm.get_current_session()
        assert refreshed is not None
        assert refreshed.last_heartbeat > old_hb

        fresh_pm.exit_possession(session.session_id)

    def test_possession_eviction(self, fresh_pm, interfaces_mod):
        """Eviction force-terminates session."""
        session = fresh_pm.enter_possession(self._soul())
        fresh_pm.evict_possession(session.session_id, reason="test eviction")
        assert not fresh_pm.is_possessed()


# =========================================================================
# Scenario 2: Ego / Autonomous Mode (自身模式)
# =========================================================================


class TestEgoMode:
    """Full chain: EgoEngine → Heartbeat → Interest → Task Gen → Dispatch."""

    @pytest.fixture()
    def ego_mod(self):
        return _import("organs.D_Genesis.organs.ego_engine")

    @pytest.fixture()
    def bridge_mod(self):
        return _import("organs.D_Execution.organs.engine.ego_task_bridge")

    @pytest.fixture()
    def loop_mod(self):
        return _import("organs.D_Execution.organs.engine.ego_dispatch_loop")

    @pytest.fixture()
    def fresh_ego(self, ego_mod):
        return ego_mod.EgoEngine(
            config={
                "boredom_threshold": 0.01,
                "curiosity_threshold": 0.3,
                "dopamine_cooldown": 0.0,
                "max_concurrent_tasks": 5,
            }
        )

    # -- tests -----------------------------------------------------------

    def test_ego_engine_instantiation(self, fresh_ego):
        """EgoEngine can be created with custom config."""
        assert fresh_ego is not None
        state = fresh_ego.get_state()
        assert isinstance(state, dict)
        assert "dopamine_level" in state

    def test_ego_interest_management(self, fresh_ego):
        """Can register, boost, and decay interests."""
        ip = fresh_ego.register_interest("machine_learning", initial_score=0.5)
        assert ip.topic == "machine_learning"
        assert ip.score == pytest.approx(0.5, abs=0.01)

        new_score = fresh_ego.boost_interest("machine_learning", 0.3)
        assert new_score > 0.5

        count = fresh_ego.decay_interests()
        assert isinstance(count, int)

    def test_ego_engine_heartbeat_generates_tasks(self, fresh_ego):
        """EgoEngine generates tasks when bored."""
        fresh_ego.register_interest("security", initial_score=0.8)
        # Force boredom by back-dating last_activity
        fresh_ego._last_activity = time.time() - 600

        tasks = fresh_ego.heartbeat()
        assert isinstance(tasks, list)
        # With boredom threshold 0.01 and an interest registered, expect tasks
        if len(tasks) == 0:
            pytest.fail(
                "heartbeat() returned 0 tasks despite forced boredom — "
                "check boredom_threshold & interest score vs curiosity_threshold"
            )

    def test_ego_dopamine_feedback(self, fresh_ego):
        """Reward/punishment affects dopamine level."""
        initial = fresh_ego.get_dopamine_level()
        task = fresh_ego.generate_exploration_task("testing")
        fresh_ego.reward(task.task_id, success=True, magnitude=1.0)
        assert fresh_ego.get_dopamine_level() > initial

    def test_ego_task_bridge_propose_submit(self, bridge_mod):
        """EgoTaskBridge can propose and submit tasks."""
        bridge = bridge_mod.EgoTaskBridge()
        task = bridge.propose_task(
            interest="python",
            description="Learn async patterns",
            priority=5,
            estimated_cost=2.0,
        )
        assert task.task_id
        assert task.status == "pending"

        ok = bridge.submit_task(task.task_id)
        assert ok is True

    def test_ego_dispatch_loop_tick(self, ego_mod, bridge_mod, loop_mod):
        """EgoDispatchLoop.tick() dispatches tasks through the pipeline."""
        engine = ego_mod.EgoEngine(config={"boredom_threshold": 0.01, "dopamine_cooldown": 0.0})
        engine.register_interest("ops", initial_score=0.9)
        engine._last_activity = time.time() - 600

        bridge = bridge_mod.EgoTaskBridge()

        # Mock scheduler: just record what we receive
        scheduler = MagicMock()
        scheduler.submit = MagicMock(return_value="sched-001")

        loop = loop_mod.EgoDispatchLoop(ego_engine=engine, task_bridge=bridge, scheduler=scheduler)
        results = loop.tick()
        assert isinstance(results, list)

    def test_ego_complete_task_updates_status(self, fresh_ego):
        """complete_task marks task done/failed."""
        task = fresh_ego.generate_exploration_task("devops")
        result = fresh_ego.complete_task(task.task_id, success=True)
        assert result is not None
        assert result.status in ("completed", "done", "success")


# =========================================================================
# Scenario 3: Swarm Mode (蜂群模式)
# =========================================================================


class TestSwarmMode:
    """Full chain: Spawn → Active → Dispatch → Heartbeat → Reap → Bundle."""

    @pytest.fixture()
    def swarm_interfaces(self):
        return _import("nucleus.Z_Spore.interfaces.swarm")

    @pytest.fixture()
    def slm_mod(self):
        return _import("organs.D_Execution.organs.swarm_lifecycle_manager")

    @pytest.fixture()
    def spore_mod(self):
        return _import("organs.D_Execution.organs.engine.spore_registry")

    @pytest.fixture()
    def hatcher_mod(self):
        return _import("organs.D_Execution.organs.engine.hatcher")

    @pytest.fixture()
    def state_store_mod(self):
        return _import("organs.D_Execution.organs.engine.swarm_state_store")

    @pytest.fixture()
    def mock_hatcher(self, swarm_interfaces):
        """Hatcher mock that returns a fake WorkerHandle."""
        hatcher = MagicMock()

        def _fake_hatch(spore_config, task_prompt, eu_budget, **kwargs):
            return swarm_interfaces.WorkerHandle(
                worker_id=f"w-{time.time_ns()}",
                spore_id=spore_config.get("id", "test-spore"),
                pid=os.getpid(),
                state=swarm_interfaces.WorkerState.ACTIVE,
                eu_budget=eu_budget,
            )

        hatcher.hatch = MagicMock(side_effect=_fake_hatch)
        hatcher.terminate = MagicMock()
        hatcher.cancel = MagicMock(return_value=True)
        return hatcher

    @pytest.fixture()
    def mock_spore_registry(self, spore_mod):
        """SporeRegistry mock with a single test spore."""
        reg = MagicMock(spec=spore_mod.SporeRegistry)
        reg.get_spore = MagicMock(
            return_value={
                "id": "test-spore",
                "capabilities": ["code.generation"],
                "handler_type": "internal_thread",
                "command": "echo hello",
            }
        )
        reg.find_spore_by_capability = MagicMock(
            return_value={
                "id": "test-spore",
                "capabilities": ["code.generation"],
                "handler_type": "internal_thread",
                "command": "echo hello",
            }
        )
        return reg

    @pytest.fixture()
    def fresh_slm(self, slm_mod, mock_spore_registry, mock_hatcher):
        return slm_mod.SwarmLifecycleManager(
            spore_registry=mock_spore_registry,
            hatcher=mock_hatcher,
        )

    # -- tests -----------------------------------------------------------

    def test_worker_state_enum(self, swarm_interfaces):
        """WorkerState enum has expected values."""
        ws = swarm_interfaces.WorkerState
        assert ws.SPORE.value == "SPORE"
        assert ws.HATCHING.value == "HATCHING"
        assert ws.ACTIVE.value == "ACTIVE"
        assert ws.REAPED.value == "REAPED"

    def test_worker_handle_creation(self, swarm_interfaces):
        """WorkerHandle dataclass can be instantiated."""
        h = swarm_interfaces.WorkerHandle(
            worker_id="w-1",
            spore_id="test",
            pid=1234,
            state=swarm_interfaces.WorkerState.ACTIVE,
            eu_budget=100.0,
        )
        assert h.eu_remaining == 100.0
        assert h.eu_pct_remaining == pytest.approx(1.0)

    def test_swarm_lifecycle_manager_instantiation(self, fresh_slm):
        """SwarmLifecycleManager can be instantiated with mocked deps."""
        assert fresh_slm is not None
        active = fresh_slm.list_active()
        assert isinstance(active, list)

    def test_swarm_hatch_worker(self, fresh_slm, swarm_interfaces):
        """hatch() returns a WorkerHandle in ACTIVE state."""
        handle = fresh_slm.hatch(
            spore_id="test-spore",
            task_prompt="Hello world",
            eu_budget=50.0,
        )
        assert handle is not None
        assert handle.state == swarm_interfaces.WorkerState.ACTIVE
        assert handle.eu_budget == 50.0

    def test_swarm_spawn_by_capability(self, fresh_slm, swarm_interfaces):
        """spawn() resolves capability → spore → hatch."""
        handle = fresh_slm.spawn(
            capability="code.generation",
            eu_budget=30.0,
            task_prompt="Generate code",
        )
        assert handle is not None
        assert handle.state == swarm_interfaces.WorkerState.ACTIVE

    def test_swarm_dispatch_parallel(self, fresh_slm):
        """dispatch_parallel spawns multiple workers."""
        handles = fresh_slm.dispatch_parallel(
            capabilities=["code.generation", "code.generation"],
            task_prompt="Parallel task",
            eu_budget=20.0,
        )
        assert isinstance(handles, list)
        assert len(handles) >= 2

    def test_swarm_heartbeat_and_stale_detection(self, fresh_slm):
        """Stale workers detected after heartbeat timeout."""
        handle = fresh_slm.hatch("test-spore", "task", 10.0)

        # Heartbeats live on the internal WorkerPool (_pool), not on the manager
        fresh_slm._pool._heartbeats[handle.worker_id] = time.time() - 60
        stale = fresh_slm.get_stale_workers()
        assert handle.worker_id in stale

    def test_swarm_ping_heartbeat(self, fresh_slm):
        """ping_heartbeat refreshes worker's heartbeat timestamp."""
        handle = fresh_slm.hatch("test-spore", "task", 10.0)
        fresh_slm._pool._heartbeats[handle.worker_id] = time.time() - 60

        fresh_slm.ping_heartbeat(handle.worker_id)
        stale = fresh_slm.get_stale_workers()
        assert handle.worker_id not in stale

    def test_swarm_reap_produces_bundle(self, fresh_slm, swarm_interfaces):
        """Reaping a worker produces WorkerBundle."""
        handle = fresh_slm.hatch("test-spore", "task", 10.0)
        bundle = fresh_slm.reap(handle, reason="test-reap")
        assert isinstance(bundle, swarm_interfaces.WorkerBundle)
        assert bundle.handle.worker_id == handle.worker_id

    def test_swarm_state_persistence(self, tmp_path, state_store_mod, swarm_interfaces):
        """SwarmStateStore persists and recovers state."""
        db = tmp_path / "swarm.db"
        store = state_store_mod.SwarmStateStore(db_path=str(db))

        handle = swarm_interfaces.WorkerHandle(
            worker_id="w-persist-1",
            spore_id="test",
            pid=9999,
            state=swarm_interfaces.WorkerState.ACTIVE,
            eu_budget=100.0,
        )
        store.save_worker(handle)

        # Re-open store, verify recovery
        store.close()
        store2 = state_store_mod.SwarmStateStore(db_path=str(db))
        loaded = store2.load_workers()
        assert any(w["worker_id"] == "w-persist-1" for w in loaded)
        store2.close()

    def test_swarm_valid_state_transitions(self, slm_mod, swarm_interfaces):
        """_VALID_TRANSITIONS allows expected paths."""
        vt = slm_mod._VALID_TRANSITIONS
        # Transition dict uses string keys (not enum), e.g. "SPORE": {"HATCHING"}
        assert "HATCHING" in vt["SPORE"]
        assert "ACTIVE" in vt["HATCHING"]
        assert "REAPED" in vt["ACTIVE"]
        assert len(vt["REAPED"]) == 0  # terminal


# =========================================================================
# Scenario 4: Digital Twin Flow (数字分身)
# =========================================================================


class TestDigitalTwinFlow:
    """Full chain: Role → Memory → Knowledge → Context → Prompt Assembly."""

    @pytest.fixture()
    def role_mod(self):
        return _import("organs.D_Memory.organs.role_profile")

    @pytest.fixture()
    def holo_mod(self):
        return _import("organs.D_Memory.organs.holo_memory")

    @pytest.fixture()
    def fact_mod(self):
        return _import("organs.D_Memory.organs.fact_graph")

    @pytest.fixture()
    def injector_mod(self):
        return _import("organs.D_Execution.organs.engine.context_injector")

    @pytest.fixture()
    def cognitive_mod(self):
        return _import("organs.D_Execution.organs.engine.cognitive_bus")

    @pytest.fixture()
    def unified_mem_mod(self):
        return _import("organs.D_Memory.organs.unified_memory_api")

    # -- tests -----------------------------------------------------------

    def test_role_profile_creation(self, role_mod):
        """RoleProfile can be created with persona and permissions."""
        from datetime import datetime

        personality = role_mod.Personality(
            traits=["analytical", "detail-oriented"],
            communication_style="formal",
            decision_making="data-driven",
            expertise_areas=["python", "architecture"],
            work_style="methodical",
        )
        permissions = role_mod.Permissions(
            access_level=7,
            allowed_operations=["read", "write", "execute"],
            resource_quota={"eu": 200},
            domain_access=["D-Execution", "D-Memory"],
        )
        state = role_mod.RoleState(
            current_task=None,
            active_worker=None,
            last_active=datetime.now(),
            session_count=0,
            status="active",
        )
        profile = role_mod.RoleProfile(
            role_id="test-engineer",
            name="Test Engineer",
            type=role_mod.RoleType.DEVELOPER,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=personality,
            permissions=permissions,
            state=state,
            metadata={},
        )
        assert profile.role_id == "test-engineer"
        assert profile.validate()

        d = profile.to_dict()
        assert d["role_id"] == "test-engineer"
        roundtrip = role_mod.RoleProfile.from_dict(d)
        assert roundtrip.role_id == profile.role_id

    def test_holo_memory_write_read(self, tmp_path, holo_mod):
        """HoloMemory can write and read back data."""
        db = str(tmp_path / "holo.db")
        mem = holo_mod.HoloMemory(db_path=db)

        mem.write("test_key", "hello world", importance=0.8)
        val = mem.read("test_key")
        assert val == "hello world"

    def test_holo_memory_consolidate(self, tmp_path, holo_mod):
        """HoloMemory can consolidate WM → LTM."""
        db = str(tmp_path / "holo2.db")
        mem = holo_mod.HoloMemory(db_path=db)

        mem.write("cons_key", "consolidate me", importance=0.9)
        result = mem.consolidate("cons_key")
        assert isinstance(result, bool)

    def test_holo_memory_stats(self, tmp_path, holo_mod):
        """HoloMemory reports stats."""
        db = str(tmp_path / "holo3.db")
        mem = holo_mod.HoloMemory(db_path=db)
        stats = mem.get_stats()
        assert isinstance(stats, dict)

    def test_fact_graph_triple_store(self, tmp_path, fact_mod):
        """FactGraph stores and queries triples."""
        db = str(tmp_path / "facts.db")
        fg = fact_mod.FactGraph(db_path=db)

        fact_id = fg.add_fact("user", "expertise", "python")
        assert fact_id

        results = fg.query(sub="user")
        assert isinstance(results, list)
        assert len(results) >= 1
        assert any(r.get("obj") == "python" or r.get("object") == "python" for r in results)

    def test_fact_graph_multiple_triples(self, tmp_path, fact_mod):
        """FactGraph handles batch triple insertion."""
        db = str(tmp_path / "facts2.db")
        fg = fact_mod.FactGraph(db_path=db)

        ids = fg.add_facts(
            [
                ("alice", "knows", "bob", None),
                ("bob", "knows", "charlie", None),
                ("alice", "works_at", "acme", {"department": "eng"}),
            ]
        )
        assert len(ids) == 3

        results = fg.query(sub="alice")
        assert len(results) >= 2

    def test_fact_graph_knowledge_digest(self, tmp_path, fact_mod):
        """FactGraph produces a knowledge digest."""
        db = str(tmp_path / "facts3.db")
        fg = fact_mod.FactGraph(db_path=db)
        fg.add_fact("system", "version", "1.0")

        digest = fg.get_knowledge_digest()
        assert isinstance(digest, dict)

    def test_context_injector_prompt_assembly(self, injector_mod, tmp_path):
        """ContextInjector builds persona-injected prompt."""
        ci = injector_mod.ContextInjector
        prompt = ci.generate_hifi_prompt(
            persona="engineer",
            task_msg={"summary": "write auth module", "details": "JWT based"},
            workspace_path=str(tmp_path),
        )
        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert "engineer" in prompt.lower() or "IDENTITY" in prompt

    def test_context_injector_env_preparation(self, injector_mod, tmp_path):
        """ContextInjector.prepare_environment sets env vars."""
        ci = injector_mod.ContextInjector
        env = ci.prepare_environment(
            persona="builder",
            workspace_path=str(tmp_path),
        )
        assert isinstance(env, dict)

    def test_cognitive_bus_persona_switching(self, cognitive_mod):
        """CognitiveBus can switch personas."""
        bus = cognitive_mod.CognitiveBus()

        bus.set_persona("@Builder")
        assert bus.active_persona == "@Builder"

        bus.set_persona("@Sage")
        assert bus.active_persona == "@Sage"

    def test_cognitive_bus_invalid_persona(self, cognitive_mod):
        """CognitiveBus rejects invalid persona names."""
        bus = cognitive_mod.CognitiveBus()
        with pytest.raises((ValueError, KeyError, AttributeError)):
            bus.set_persona("@InvalidPersona")

    def test_cognitive_bus_think_possession_mode(self, cognitive_mod):
        """CognitiveBus.think() in Possession mode returns None (external AI)."""
        bus = cognitive_mod.CognitiveBus(mode="Possession")
        result = bus.think(
            prompt="What is 2+2?",
            context={"domain": "math"},
        )
        # In Possession mode, think() prints and returns None
        assert result is None

    def test_unified_memory_api_health(self, unified_mem_mod, tmp_path, holo_mod, fact_mod):
        """UnifiedMemoryAPI health_check works with real subsystems."""
        holo = holo_mod.HoloMemory(db_path=str(tmp_path / "u_holo.db"))
        fg = fact_mod.FactGraph(db_path=str(tmp_path / "u_fg.db"))

        api = unified_mem_mod.UnifiedMemoryAPI(
            holo_memory=holo,
            fact_graph=fg,
        )
        health = api.health_check()
        assert isinstance(health, dict)

    def test_full_twin_pipeline(self, tmp_path, role_mod, fact_mod, injector_mod):
        """Full digital twin pipeline: init → store → inject → prompt."""
        from datetime import datetime

        # 1. Create role config
        personality = role_mod.Personality(
            traits=["creative"],
            communication_style="casual",
            decision_making="intuitive",
            expertise_areas=["python", "ML"],
            work_style="agile",
        )
        permissions = role_mod.Permissions(
            access_level=5,
            allowed_operations=["read", "write"],
            resource_quota={"eu": 100},
            domain_access=["D-Memory"],
        )
        state = role_mod.RoleState(
            current_task=None,
            active_worker=None,
            last_active=datetime.now(),
            session_count=0,
            status="active",
        )
        profile = role_mod.RoleProfile(
            role_id="twin-test",
            name="Twin Test",
            type=role_mod.RoleType.CUSTOM,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=personality,
            permissions=permissions,
            state=state,
            metadata={"twin": True},
        )
        assert profile.validate()

        # 2. Store user knowledge in FactGraph
        fg = fact_mod.FactGraph(db_path=str(tmp_path / "twin_fg.db"))
        fg.add_fact("user", "expertise", "python")
        fg.add_fact("user", "preference", "pytest")
        fg.add_fact("user", "project", "SharedBrain")

        # 3. Query knowledge back
        knowledge = fg.query(sub="user")
        assert len(knowledge) >= 3

        # 4. Build context-injected prompt
        ci = injector_mod.ContextInjector
        prompt = ci.generate_hifi_prompt(
            persona=profile.name,
            task_msg={
                "summary": "implement auth module",
                "details": f"User knows: {[k.get('obj', k.get('object', '')) for k in knowledge]}",
            },
            workspace_path=str(tmp_path),
        )
        assert isinstance(prompt, str)
        assert len(prompt) > 0
