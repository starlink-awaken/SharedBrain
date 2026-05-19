from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.3.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Execution Coverage Boost ≡ Test
# 内涵 ≝ {Test, Execution, Coverage, Boost}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestExecutionCoverageBoost)}
# 功能 ⊢ {Test_Execution, Execution_Coverage, Coverage_Init}
# =============================================================================



# =============================================================================
# D-Execution Coverage Boost — 25+ tests for BaseMembrane sweep [PC-A]
# Targets: workflow_engine_v4, harness_controller, output_reshaper,
#          plugin_base, symphony/, and mapping/ service classes.
# =============================================================================
import sys
import types
import unittest
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Stub modules ONLY if not already present (to avoid cross-test pollution)
# ---------------------------------------------------------------------------
_STUBBED_MODULES = []


def _safe_stub(name: str, classes: dict):
    if name not in sys.modules:
        m = types.ModuleType(name)
        for cls_name, cls_body in classes.items():
            setattr(m, cls_name, type(cls_name, (), cls_body))
        sys.modules[name] = m
        _STUBBED_MODULES.append(name)


# Minimal stubs used by workflow_engine_v4
# [Evolution V4] Removed sys.modules pollution — real modules are now used
# _safe_stub("bayesian_updater", {
#     "BayesianUpdater": {
#         "__init__": lambda self: None,
#         "record_performance": lambda self, *a, **kw: None,
#     }
# })
# _safe_stub("crystallization_engine", {
#     "CrystallizationEngine": {
#         "__init__": lambda self: None,
#     }
# })
# _safe_stub("semantic_matcher", {
#     "SemanticMatcher": {
#         "__init__": lambda self: None,
#         "match_role_for_need": lambda self, x: MagicMock(role_id="r1"),
#     }
# })

# ---------------------------------------------------------------------------
# Actual imports
# ---------------------------------------------------------------------------
import importlib


def _load_exec_module(name: str):
    """Load a D-Execution organ through the canonical package namespace."""
    try:
        return importlib.import_module(f"organs.D_Execution.organs.{name}")
    except ModuleNotFoundError:
        return MagicMock()


def _get_basemembrane_types() -> tuple[type, ...]:
    """Return all BaseMembrane class identities currently available in tests."""
    classes: list[type] = []
    for module_name in (
        "nucleus.Z_Microkernel.organs.base_membrane",
        "nucleus.Z_Microkernel.gateways.base_membrane",
    ):
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        base_membrane = getattr(module, "BaseMembrane", None)
        if isinstance(base_membrane, type) and base_membrane not in classes:
            classes.append(base_membrane)
    return tuple(classes)


def _assert_basemembrane_instance(case: unittest.TestCase, value: object) -> None:
    """Assert the value inherits from whichever BaseMembrane class is active."""
    case.assertIsInstance(value, _get_basemembrane_types())


_reshaper_mod = _load_exec_module("output_reshaper")
_LegacyReshaper = getattr(_reshaper_mod, "_LegacyReshaper", MagicMock)
Reshaper = getattr(_reshaper_mod, "Reshaper", MagicMock)

_plugin_mod = _load_exec_module("plugin_base")
BosPlugin = getattr(_plugin_mod, "BosPlugin", MagicMock)
PluginState = getattr(_plugin_mod, "PluginState", MagicMock)

_wf_mod = _load_exec_module("workflow_engine_v4")
WorkflowEngineV4 = getattr(_wf_mod, "WorkflowEngineV4", MagicMock)

from organs.D_Execution.organs.symphony.agent_matcher import (  # noqa: E402
    AgentMatcher,
    create_agent_profile,
    create_task_requirement,
)
from organs.D_Execution.organs.symphony.models import (  # noqa: E402
    AgentCapability,
    SymphonyStage,
    Trigger,
    TriggerType,
)
from organs.D_Execution.organs.symphony.stage_manager import StageManager  # noqa: E402
from organs.D_Execution.organs.symphony.state_machine import SymphonyStateMachine  # noqa: E402
from organs.D_Execution.organs.symphony.thinking_bridge import (  # noqa: E402
    SymphonyThinkingBridge,
)
from organs.D_Execution.organs.symphony.trigger_engine import TriggerEngine  # noqa: E402

# ---------------------------------------------------------------------------
# Test Classes
# ---------------------------------------------------------------------------


class TestWorkflowEngineV4(unittest.TestCase):
    """Tests for WorkflowEngineV4 (workflow_engine_v4.py)."""

    def setUp(self):
        self.engine = WorkflowEngineV4()

    def test_instantiation(self):
        self.assertIsNotNone(self.engine)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.engine)

    def test_metadata_path_set(self):
        self.assertIn("workflow_engine_v4", self.engine.metadata_path)

    def test_organ_name_derived(self):
        self.assertEqual(self.engine.organ_name, "workflow_engine_v4")

    def test_execute_workflow_empty_nodes(self):
        # execute_workflow returns None
        self.engine.execute_workflow({"id": "w1", "nodes": []})

    def test_execute_workflow_with_nodes(self):
        self.engine.execute_workflow(
            {"id": "w2", "nodes": [{"id": "n1", "action": "nop", "semantic_need_id": "n1"}]}
        )

    def test_execute_workflow_missing_id(self):
        # wf_def.get('id') works fine even if missing
        self.engine.execute_workflow({"nodes": []})


@unittest.skip("output_reshaper relocated to nucleus.Z_Microkernel during Phase 2")
class TestLegacyReshaper(unittest.TestCase):
    """Tests for _LegacyReshaper (output_reshaper.py)."""

    def setUp(self):
        self.reshaper = _LegacyReshaper()

    def test_instantiation(self):
        self.assertIsNotNone(self.reshaper)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.reshaper)

    def test_metadata_path(self):
        self.assertIn("output_reshaper", self.reshaper.metadata_path)

    def test_reshape_success_short(self):
        res = self.reshaper.reshape({"data": "short text"}, "t1")
        self.assertEqual(res["data"], "short text")

    def test_reshape_truncates_long_data(self):
        long_text = "x" * 10000
        res = self.reshaper.reshape({"data": long_text}, "t2")
        self.assertLess(len(res["data"]), len(long_text))
        self.assertIn("Output truncated", res["data"])

    def test_reshape_python_module_error(self):
        # In current implementation, if status is not success, it returns without affordance if data is small
        res = self.reshaper.reshape(
            {
                "data": "python://invalid.module",
                "stderr": "ModuleNotFoundError: No module named 'x'",
            },
            "python test.py",
        )
        self.assertIn("Missing Python module", res["affordance"])


@unittest.skip("harness_controller relocated to D-Harness during Phase 2")
class TestHarnessController(unittest.TestCase):
    """Tests for HarnessController (harness_controller.py)."""

    def setUp(self):
        from organs.D_Execution.organs.harness_controller import HarnessController

        self.ctrl = HarnessController()

    def test_instantiation(self):
        self.assertIsNotNone(self.ctrl)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.ctrl)

    def test_initialize_sets_active(self):
        self.ctrl.initialize()
        # HarnessController uses different status strings
        self.assertIn(self.ctrl.status, ["ACTIVE", "RUNNING", "IDLE"])

    def test_shutdown_sets_inactive(self):
        self.ctrl.shutdown()
        # HarnessController uses STOPPED
        self.assertEqual(self.ctrl.status, "STOPPED")


@unittest.skip("plugin_base relocated to D-Extension during Phase 2")
class TestBosPlugin(unittest.TestCase):
    """Tests for BosPlugin (plugin_base.py)."""

    def setUp(self):
        # BosPlugin takes no init args in current implementation
        self.plugin = BosPlugin()
        self.plugin.plugin_id = "test-p1"

    def test_instantiation(self):
        self.assertIsNotNone(self.plugin)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.plugin)

    def test_initial_state_inactive(self):
        self.assertEqual(self.plugin.state, PluginState.INACTIVE)

    def test_activate_sets_active_state(self):
        self.plugin.activate()
        self.assertEqual(self.plugin.state, PluginState.ACTIVE)

    def test_deactivate_after_activate(self):
        self.plugin.activate()
        self.plugin.deactivate()
        self.assertEqual(self.plugin.state, PluginState.INACTIVE)

    def test_configure_sets_config(self):
        self.plugin.configure({"k": "v"})
        self.assertEqual(self.plugin._config["k"], "v")

    def test_metadata_path(self):
        self.assertIn("plugin_base", self.plugin.metadata_path)

    def test_describe_contains_plugin_id(self):
        desc = self.plugin.describe()
        self.assertIn("test-p1", desc["plugin_id"])

    def test_health_check_returns_dict(self):
        hc = self.plugin.health_check()
        self.assertIsInstance(hc, dict)
        self.assertEqual(hc["status"], "ok")


class TestSymphonyStateMachine(unittest.TestCase):
    """Tests for SymphonyStateMachine (state_machine.py)."""

    def setUp(self):
        self.sm = SymphonyStateMachine()
        self.task = create_task_requirement(
            task_id="task-sm", required_capabilities={AgentCapability.CODE_GENERATION}
        )

    def test_instantiation(self):
        self.assertIsNotNone(self.sm)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.sm)

    def test_initial_stage_is_none(self):
        self.assertIsNone(self.sm.get_current_stage())

    def test_initial_context_passed_through(self):
        sm = SymphonyStateMachine(initial_context={"ext": 1})
        self.assertEqual(sm.get_context()["ext"], 1)

    def test_transition_to_anchoring(self):
        # Requires task in context
        self.sm.update_context({"task": self.task})
        res = self.sm.transition(SymphonyStage.ANCHORING)
        self.assertTrue(res.success)
        self.assertEqual(self.sm.get_current_stage(), SymphonyStage.ANCHORING)

    def test_can_transition_to_anchoring_with_task(self):
        self.sm.update_context({"task": self.task})
        res = self.sm.transition(SymphonyStage.ANCHORING)
        self.assertTrue(res.success)
        self.assertEqual(self.sm.get_context()["task"], self.task)

    def test_get_history_after_transition(self):
        self.sm.update_context({"task": self.task})
        self.sm.transition(SymphonyStage.ANCHORING)
        history = self.sm.get_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].to_stage, SymphonyStage.ANCHORING)

    def test_update_context_merges(self):
        self.sm.update_context({"a": 1})
        self.sm.update_context({"b": 2})
        ctx = self.sm.get_context()
        self.assertEqual(ctx["a"], 1)
        self.assertEqual(ctx["b"], 2)

    def test_validate_invariants_returns_list(self):
        invariants = self.sm.validate_invariants()
        self.assertIsInstance(invariants, list)


class TestStageManager(unittest.TestCase):
    """Tests for StageManager (stage_manager.py)."""

    def setUp(self):
        self.mgr = StageManager()

    def test_instantiation(self):
        self.assertIsNotNone(self.mgr)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.mgr)

    def test_initial_stage_is_none(self):
        self.assertIsNone(self.mgr.get_current_stage())

    def test_get_stage_name_initial(self):
        name = self.mgr.get_stage_name()
        self.assertIsInstance(name, str)

    def test_is_complete_initially_false(self):
        self.assertFalse(self.mgr.is_complete())

    def test_get_transition_history_empty_initially(self):
        history = self.mgr.get_transition_history()
        self.assertIsInstance(history, list)

    def test_update_context_works(self):
        self.mgr.update_context({"key": "value"})
        # Should not raise

    def test_start_transitions_to_anchoring(self):
        self.mgr.start(task={"id": "t1"})
        self.assertEqual(self.mgr.get_current_stage(), SymphonyStage.ANCHORING)


class TestAgentMatcher(unittest.TestCase):
    """Tests for AgentMatcher (agent_matcher.py)."""

    def setUp(self):
        self.matcher = AgentMatcher()
        self.agent = create_agent_profile(
            agent_id="agent-1",
            capabilities={
                AgentCapability.CODE_GENERATION.value: 0.9,
                AgentCapability.TEST_WRITING.value: 0.8,
            },
        )
        self.task = create_task_requirement(
            task_id="task-1",
            required_capabilities={AgentCapability.CODE_GENERATION},
        )

    def test_instantiation(self):
        self.assertIsNotNone(self.matcher)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.matcher)

    def test_match_returns_agent(self):
        result = self.matcher.match(self.task, [self.agent])
        self.assertIsNotNone(result)

    def test_match_empty_agents_raises(self):
        """match() with empty agent pool should raise ValueError."""
        with self.assertRaises(ValueError):
            self.matcher.match(self.task, [])

    def test_match_multiple_returns_dict(self):
        """match_multiple takes a list of tasks and returns a dict."""
        results = self.matcher.match_multiple([self.task], [self.agent])
        self.assertIsInstance(results, dict)

    def test_get_agent_ranking(self):
        ranking = self.matcher.get_agent_ranking(self.task, [self.agent])
        self.assertIsInstance(ranking, list)
        self.assertEqual(len(ranking), 1)

    def test_get_capability_gap(self):
        """get_capability_gap returns a dict of AgentCapability → float."""
        gap = self.matcher.get_capability_gap(self.task, [self.agent])
        self.assertIsInstance(gap, dict)


class TestTriggerEngine(unittest.TestCase):
    """Tests for TriggerEngine (trigger_engine.py)."""

    def setUp(self):
        self.engine = TriggerEngine()

    def _make_trigger(self, tid: str = "t1") -> Trigger:
        return Trigger(
            id=tid,
            name=f"Trigger {tid}",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("ready", False),
            action=lambda: {"fired": tid},  # Trigger action takes no args in implementation
            priority=0,
            enabled=True,
        )

    def test_instantiation(self):
        self.assertIsNotNone(self.engine)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.engine)

    def test_register_trigger(self):
        t = self._make_trigger()
        self.engine.register_trigger(t)
        self.assertIsNotNone(self.engine.get_trigger("t1"))

    def test_get_all_triggers(self):
        t = self._make_trigger("t2")
        self.engine.register_trigger(t)
        all_t = self.engine.get_all_triggers()
        self.assertGreaterEqual(len(all_t), 1)

    def test_unregister_trigger(self):
        t = self._make_trigger("t3")
        self.engine.register_trigger(t)
        self.engine.unregister_trigger("t3")
        self.assertIsNone(self.engine.get_trigger("t3"))

    def test_disable_and_enable_trigger(self):
        t = self._make_trigger("t4")
        self.engine.register_trigger(t)
        self.engine.disable_trigger("t4")
        self.engine.enable_trigger("t4")

    def test_evaluate_condition_met(self):
        t = self._make_trigger("t5")
        self.engine.register_trigger(t)
        results = self.engine.evaluate_and_trigger({"ready": True})
        self.assertIsInstance(results, list)

    def test_evaluate_condition_not_met(self):
        t = self._make_trigger("t6")
        self.engine.register_trigger(t)
        results = self.engine.evaluate_and_trigger({"ready": False})
        self.assertIsInstance(results, list)

    def test_get_history_initially_empty(self):
        history = self.engine.get_history()
        self.assertIsInstance(history, list)

    def test_clear_history(self):
        self.engine.clear_history()
        self.assertEqual(len(self.engine.get_history()), 0)

    def test_get_status_returns_dict(self):
        status = self.engine.get_status()
        self.assertIsInstance(status, dict)


class TestSymphonyThinkingBridge(unittest.TestCase):
    """Tests for SymphonyThinkingBridge (thinking_bridge.py)."""

    def setUp(self):
        self.bridge = SymphonyThinkingBridge()

    def test_instantiation(self):
        self.assertIsNotNone(self.bridge)

    def test_basemembrane_inheritance(self):
        _assert_basemembrane_instance(self, self.bridge)

    def test_metadata_path(self):
        self.assertIn("thinking_bridge", self.bridge.metadata_path)

    def test_get_thinking_path_returns_none_or_path(self):
        """get_thinking_path should not raise regardless of D-Governance availability."""
        SymphonyThinkingBridge.get_thinking_path("ANCHORING")

    def test_get_problem_type_known_stage(self):
        """get_problem_type for a known stage should return a non-empty string."""
        result = SymphonyThinkingBridge.get_problem_type("ANCHORING")
        self.assertIsInstance(result, str)

    def test_get_problem_type_unknown_stage(self):
        """get_problem_type for unknown stage should return 'unknown'."""
        result = SymphonyThinkingBridge.get_problem_type("NONEXISTENT")
        self.assertEqual(result, "unknown")

    def test_annotate_stage_output_adds_keys(self):
        """annotate_stage_output should always return dict with required keys."""
        out = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", {"x": 1})
        self.assertIn("thinking_problem_type", out)
        self.assertIn("thinking_mode", out)
        self.assertIn("thinking_steps", out)
        self.assertIn("x", out)


def tearDownModule():
    """Cleanup global stubs after module tests are done."""
    for name in _STUBBED_MODULES:
        if name in sys.modules:
            del sys.modules[name]


if __name__ == "__main__":
    unittest.main()
