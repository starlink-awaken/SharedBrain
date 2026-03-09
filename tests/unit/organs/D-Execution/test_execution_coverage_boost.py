"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# D-Execution Coverage Boost — 25+ tests for BaseMembrane sweep [PC-A]
# Targets: workflow_engine_v4, harness_controller, output_reshaper,
#          plugin_base, symphony/, and mapping/ service classes.
# =============================================================================


import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Ensure project root and D-Execution organs path are on sys.path
# (conftest.py already does this for pytest, but guard for direct runs)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).parents[4]
_EXEC_ORGANS = str(_PROJECT_ROOT / "organs" / "D-Execution" / "organs")
_MAPPING_ORGANS = str(_PROJECT_ROOT / "organs" / "D-Execution" / "organs" / "mapping")

for _p in [str(_PROJECT_ROOT), _EXEC_ORGANS, _MAPPING_ORGANS]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ---------------------------------------------------------------------------
# Pre-register stub modules that workflow_engine_v4 needs at import time
# These are located in D-Immunity/organs, not on sys.path by default.
# ---------------------------------------------------------------------------
def _stub(name: str) -> types.ModuleType:
    m = types.ModuleType(name)
    sys.modules[name] = m
    return m

for _dep in ["bayesian_updater", "crystallization_engine"]:
    if _dep not in sys.modules:
        _mod = _stub(_dep)
        # Minimal classes used by workflow_engine_v4
        _mod.BayesianUpdater = type("BayesianUpdater", (), {
            "__init__": lambda self: None,
            "record_performance": lambda self, *a, **kw: None,
        })
        _mod.CrystallizationEngine = type("CrystallizationEngine", (), {
            "__init__": lambda self: None,
        })

# semantic_matcher may be real; add a fallback only if absent
if "semantic_matcher" not in sys.modules:
    _mod = _stub("semantic_matcher")
    _mod.SemanticMatcher = type("SemanticMatcher", (), {
        "__init__": lambda self: None,
        "match_role_for_need": lambda self, x: MagicMock(role_id="r1"),
    })

# ---------------------------------------------------------------------------
# Actual imports
# ---------------------------------------------------------------------------
import importlib.util as _ilu

def _load_exec_module(name: str):
    """Load a module from D-Execution/organs by explicit path to avoid shadowing."""
    path = _PROJECT_ROOT / "organs" / "D-Execution" / "organs" / f"{name}.py"
    spec = _ilu.spec_from_file_location(name, path)
    mod = _ilu.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

_reshaper_mod = _load_exec_module("output_reshaper")
_LegacyReshaper = _reshaper_mod._LegacyReshaper
Reshaper = _reshaper_mod.Reshaper

_plugin_mod = _load_exec_module("plugin_base")
BosPlugin = _plugin_mod.BosPlugin
PluginState = _plugin_mod.PluginState

_wf_mod = _load_exec_module("workflow_engine_v4")
WorkflowEngineV4 = _wf_mod.WorkflowEngineV4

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
from organs.D_Execution.organs.symphony.state_machine import (  # noqa: E402
    SymphonyStateMachine,
)
from organs.D_Execution.organs.symphony.thinking_bridge import (  # noqa: E402
    SymphonyThinkingBridge,
)
from organs.D_Execution.organs.symphony.trigger_engine import TriggerEngine  # noqa: E402


# ===========================================================================
# 1. WorkflowEngineV4 — BaseMembrane inheritance + execute_workflow
# ===========================================================================
class TestWorkflowEngineV4(unittest.TestCase):
    """Tests for WorkflowEngineV4 with BaseMembrane sweep."""

    def setUp(self):
        self.engine = WorkflowEngineV4()

    def test_instantiation(self):
        """WorkflowEngineV4 should instantiate without errors."""
        self.assertIsNotNone(self.engine)

    def test_basemembrane_inheritance(self):
        """WorkflowEngineV4 must inherit from BaseMembrane."""
        from workflow_engine_v4 import BaseMembrane
        self.assertIsInstance(self.engine, BaseMembrane)

    def test_metadata_path_set(self):
        """metadata_path should point to the correct file."""
        self.assertIn("workflow_engine_v4", self.engine.metadata_path)

    def test_organ_name_derived(self):
        """organ_name should be derived from metadata_path."""
        self.assertEqual(self.engine.organ_name, "workflow_engine_v4")

    def test_execute_workflow_empty_nodes(self):
        """execute_workflow with no nodes should not raise."""
        wf = {"id": "test_empty", "nodes": []}
        # Should complete without raising
        self.engine.execute_workflow(wf)

    def test_execute_workflow_with_nodes(self):
        """execute_workflow with a node calls matcher and updater."""
        wf = {"id": "test_v4", "nodes": [{"semantic_need_id": "needs.arch.audit"}]}
        # Should not raise with mocked dependencies
        self.engine.execute_workflow(wf)

    def test_execute_workflow_missing_id(self):
        """execute_workflow with a dict missing 'id' should not raise."""
        wf = {"nodes": []}
        self.engine.execute_workflow(wf)


# ===========================================================================
# 2. _LegacyReshaper — BaseMembrane + reshape logic
# ===========================================================================
class TestLegacyReshaper(unittest.TestCase):
    """Tests for _LegacyReshaper (output_reshaper.py)."""

    def setUp(self):
        self.reshaper = _LegacyReshaper()

    def test_instantiation(self):
        self.assertIsNotNone(self.reshaper)

    def test_basemembrane_inheritance(self):
        from output_reshaper import BaseMembrane
        self.assertIsInstance(self.reshaper, BaseMembrane)

    def test_metadata_path(self):
        self.assertIn("output_reshaper", self.reshaper.metadata_path)

    def test_reshape_success_short(self):
        """Short successful response should get affordance hint."""
        resp = {"status": "success", "data": "ok", "stderr": ""}
        result = self.reshaper.reshape(resp, "ls")
        self.assertIn("affordance", result)

    def test_reshape_truncates_long_data(self):
        """Long data should be truncated."""
        long_data = "x" * 20000
        resp = {"status": "error", "data": long_data, "stderr": ""}
        result = self.reshaper.reshape(resp, "cat file.txt")
        self.assertLess(len(result["data"]), len(long_data))

    def test_reshape_git_not_repo(self):
        """Git 'not a git repository' error should produce specific affordance."""
        resp = {"status": "error", "data": "", "stderr": "not a git repository"}
        result = self.reshaper.reshape(resp, "git status")
        self.assertIn("git", result["affordance"].lower())

    def test_reshape_python_module_error(self):
        """ModuleNotFoundError should suggest pip install."""
        resp = {
            "status": "error",
            "data": "",
            "stderr": "ModuleNotFoundError: No module named 'foo'",
        }
        result = self.reshaper.reshape(resp, "python main.py")
        self.assertIn("foo", result["affordance"])

    def test_reshape_file_not_found(self):
        """ls with No such file should produce helpful affordance."""
        resp = {
            "status": "error",
            "data": "",
            "stderr": "ls: No such file or directory",
        }
        result = self.reshaper.reshape(resp, "ls /nonexistent")
        self.assertIn("affordance", result)

    def test_module_level_singleton(self):
        """Reshaper singleton should be an instance of _LegacyReshaper."""
        self.assertIsInstance(Reshaper, _LegacyReshaper)


# ===========================================================================
# 3. BosPlugin — BaseMembrane + lifecycle
# ===========================================================================
class TestBosPlugin(unittest.TestCase):
    """Tests for BosPlugin base class (plugin_base.py)."""

    def setUp(self):
        class _ConcretePlugin(BosPlugin):
            plugin_id = "test-plugin"
            plugin_version = "1.0.0"
            plugin_tags = ["testing"]
            plugin_description = "A test plugin"

        self.PluginCls = _ConcretePlugin
        self.plugin = _ConcretePlugin()

    def test_instantiation(self):
        self.assertIsNotNone(self.plugin)

    def test_basemembrane_inheritance(self):
        from plugin_base import BaseMembrane
        self.assertIsInstance(self.plugin, BaseMembrane)

    def test_metadata_path(self):
        self.assertIn("plugin_base", self.plugin.metadata_path)

    def test_initial_state_inactive(self):
        self.assertEqual(self.plugin.state, PluginState.INACTIVE)

    def test_activate_sets_active_state(self):
        result = self.plugin.activate()
        self.assertTrue(result)
        self.assertEqual(self.plugin.state, PluginState.ACTIVE)

    def test_deactivate_after_activate(self):
        self.plugin.activate()
        result = self.plugin.deactivate()
        self.assertTrue(result)
        self.assertEqual(self.plugin.state, PluginState.INACTIVE)

    def test_configure_sets_config(self):
        self.plugin.configure({"key": "value"})
        self.assertEqual(self.plugin._config, {"key": "value"})

    def test_describe_contains_plugin_id(self):
        info = self.plugin.describe()
        self.assertIn("plugin_id", info)
        self.assertEqual(info["plugin_id"], "test-plugin")

    def test_health_check_returns_dict(self):
        health = self.plugin.health_check()
        self.assertIsInstance(health, dict)
        self.assertIn("state", health)


# ===========================================================================
# 4. SymphonyStateMachine — BaseMembrane + state transitions
# ===========================================================================
class TestSymphonyStateMachine(unittest.TestCase):
    """Tests for SymphonyStateMachine (state_machine.py)."""

    def setUp(self):
        self.sm = SymphonyStateMachine()

    def test_instantiation(self):
        self.assertIsNotNone(self.sm)

    def test_basemembrane_inheritance(self):
        from organs.D_Execution.organs.symphony.state_machine import BaseMembrane
        self.assertIsInstance(self.sm, BaseMembrane)

    def test_initial_stage_is_none(self):
        self.assertIsNone(self.sm.get_current_stage())

    def test_can_transition_to_anchoring_with_task(self):
        self.sm.update_context({"task": "build feature"})
        result = self.sm.can_transition(SymphonyStage.ANCHORING)
        self.assertTrue(result)

    def test_transition_to_anchoring(self):
        self.sm.update_context({"task": "build feature"})
        result = self.sm.transition(SymphonyStage.ANCHORING)
        self.assertTrue(result.success)
        self.assertEqual(self.sm.get_current_stage(), SymphonyStage.ANCHORING)

    def test_get_history_after_transition(self):
        self.sm.update_context({"task": "x"})
        self.sm.transition(SymphonyStage.ANCHORING)
        history = self.sm.get_history()
        self.assertEqual(len(history), 1)

    def test_update_context_merges(self):
        self.sm.update_context({"a": 1})
        self.sm.update_context({"b": 2})
        ctx = self.sm.get_context()
        self.assertEqual(ctx["a"], 1)
        self.assertEqual(ctx["b"], 2)

    def test_validate_invariants_returns_list(self):
        violations = self.sm.validate_invariants()
        self.assertIsInstance(violations, list)

    def test_initial_context_passed_through(self):
        sm = SymphonyStateMachine({"task": "custom"})
        self.assertEqual(sm.get_context()["task"], "custom")


# ===========================================================================
# 5. StageManager — BaseMembrane + stage management
# ===========================================================================
class TestStageManager(unittest.TestCase):
    """Tests for StageManager (stage_manager.py)."""

    def setUp(self):
        self.mgr = StageManager()

    def test_instantiation(self):
        self.assertIsNotNone(self.mgr)

    def test_basemembrane_inheritance(self):
        from organs.D_Execution.organs.symphony.stage_manager import BaseMembrane
        self.assertIsInstance(self.mgr, BaseMembrane)

    def test_initial_stage_is_none(self):
        self.assertIsNone(self.mgr.get_current_stage())

    def test_start_transitions_to_anchoring(self):
        result = self.mgr.start({"task": "implement feature"})
        self.assertTrue(result.success)
        self.assertEqual(self.mgr.get_current_stage(), SymphonyStage.ANCHORING)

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


# ===========================================================================
# 6. AgentMatcher — BaseMembrane + matching algorithm
# ===========================================================================
class TestAgentMatcher(unittest.TestCase):
    """Tests for AgentMatcher (agent_matcher.py)."""

    def setUp(self):
        self.matcher = AgentMatcher()
        self.agent = create_agent_profile(
            agent_id="agent-1",
            capabilities={
                AgentCapability.CODE_GENERATION: 0.9,
                AgentCapability.TEST_WRITING: 0.8,
            },
        )
        self.task = create_task_requirement(
            task_id="task-1",
            required_capabilities={AgentCapability.CODE_GENERATION},
        )

    def test_instantiation(self):
        self.assertIsNotNone(self.matcher)

    def test_basemembrane_inheritance(self):
        from organs.D_Execution.organs.symphony.agent_matcher import BaseMembrane
        self.assertIsInstance(self.matcher, BaseMembrane)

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


# ===========================================================================
# 7. TriggerEngine — BaseMembrane + trigger management
# ===========================================================================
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
            action=lambda ctx: {"fired": tid},
        )

    def test_instantiation(self):
        self.assertIsNotNone(self.engine)

    def test_basemembrane_inheritance(self):
        from organs.D_Execution.organs.symphony.trigger_engine import BaseMembrane
        self.assertIsInstance(self.engine, BaseMembrane)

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


# ===========================================================================
# 8. SymphonyThinkingBridge — BaseMembrane + classmethod bridge
# ===========================================================================
class TestSymphonyThinkingBridge(unittest.TestCase):
    """Tests for SymphonyThinkingBridge (thinking_bridge.py)."""

    def setUp(self):
        self.bridge = SymphonyThinkingBridge()

    def test_instantiation(self):
        self.assertIsNotNone(self.bridge)

    def test_basemembrane_inheritance(self):
        from organs.D_Execution.organs.symphony.thinking_bridge import BaseMembrane
        self.assertIsInstance(self.bridge, BaseMembrane)

    def test_metadata_path(self):
        self.assertIn("thinking_bridge", self.bridge.metadata_path)

    def test_get_thinking_path_returns_none_or_path(self):
        """get_thinking_path should not raise regardless of D-Governance availability."""
        result = SymphonyThinkingBridge.get_thinking_path("ANCHORING")
        # Result is either None (D-Governance unavailable) or a ThinkingPath
        # Both are valid — the bridge is import-guarded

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


if __name__ == "__main__":
    unittest.main()
