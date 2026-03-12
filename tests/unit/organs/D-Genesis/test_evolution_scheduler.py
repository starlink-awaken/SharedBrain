"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Owner: '@EC-4'
Layer: L3
Summary: 'Tests for EvolutionScheduler — autonomous evolution trigger system.'
Authority: organs/D-Genesis/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# Tests for EvolutionScheduler (PA-4)
# Covers: instantiation, BaseMembrane compliance, start/stop, triggers,
#         experience-driven firing, status dict, mock orchestrator integration.
# =============================================================================
import os
import sys
import time
from unittest.mock import MagicMock

# ── Path setup ────────────────────────────────────────────────────────────────
_BOS_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, _BOS_ROOT)
sys.path.insert(0, os.path.join(_BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, os.path.join(_BOS_ROOT, "organs/D-Genesis/organs"))

from evolution_scheduler import EvolutionScheduler, EvolutionTrigger  # noqa: E402

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane  # noqa: E402

# =============================================================================
# Suite: Basic lifecycle & BaseMembrane compliance
# =============================================================================

class TestEvolutionSchedulerBasics:
    def test_inherits_base_membrane(self):
        s = EvolutionScheduler()
        assert isinstance(s, BaseMembrane)

    def test_domain_is_genesis(self):
        s = EvolutionScheduler()
        assert s.domain == "D-Genesis"

    def test_not_running_by_default(self):
        s = EvolutionScheduler()
        assert not s.is_running

    def test_start_stop(self):
        s = EvolutionScheduler(check_interval_seconds=0.05)
        s.start()
        assert s.is_running
        s.stop()
        assert not s.is_running

    def test_double_start_safe(self):
        s = EvolutionScheduler(check_interval_seconds=0.05)
        s.start()
        s.start()  # should not crash or spawn extra threads
        assert s.is_running
        s.stop()

    def test_status_dict(self):
        s = EvolutionScheduler()
        status = s.get_status()
        assert "running" in status
        assert "stats" in status
        assert "triggers" in status

    def test_status_running_false_when_stopped(self):
        s = EvolutionScheduler()
        assert s.get_status()["running"] is False

    def test_status_running_true_when_started(self):
        s = EvolutionScheduler(check_interval_seconds=0.05)
        s.start()
        try:
            assert s.get_status()["running"] is True
        finally:
            s.stop()

    def test_notify_experience_no_crash(self):
        s = EvolutionScheduler()
        s.notify_experience(200)  # no orchestrator — must not crash

    def test_triggers_default(self):
        s = EvolutionScheduler()
        assert len(s._triggers) == 2
        assert s._triggers[0].name == "rl_training"
        assert s._triggers[1].name == "archetype_distillation"

    def test_check_without_orchestrator(self):
        s = EvolutionScheduler()
        s._check_and_trigger()  # no orchestrator — must not crash

    def test_stats_increment_on_check(self):
        mock_orch = MagicMock()
        s = EvolutionScheduler(
            learning_orchestrator=mock_orch,
            check_interval_seconds=0.05,
        )
        s.start()
        time.sleep(0.25)
        s.stop()
        assert s._stats["checks"] >= 1

    def test_with_mock_orchestrator_fires_rl_training(self):
        mock_orch = MagicMock()
        mock_orch.rl_engine = MagicMock()
        mock_orch.rl_engine._experience_buffer = list(range(200))
        s = EvolutionScheduler(learning_orchestrator=mock_orch)
        # Remove cooldown
        s._triggers[0].min_interval_seconds = 0
        s._check_and_trigger()
        assert s._stats["trainings"] >= 1

    def test_with_mock_orchestrator_fires_archetype_distillation(self):
        mock_orch = MagicMock()
        mock_orch.rl_engine = MagicMock()
        mock_orch.rl_engine._experience_buffer = list(range(200))
        s = EvolutionScheduler(learning_orchestrator=mock_orch)
        # Remove cooldowns on both triggers
        s._triggers[0].min_interval_seconds = 0
        s._triggers[1].min_interval_seconds = 0
        s._check_and_trigger()
        assert s._stats["distillations"] >= 1

    def test_evolution_trigger_dataclass(self):
        t = EvolutionTrigger(name="test", min_experiences=10)
        assert t.trigger_count == 0
        assert t.last_triggered == 0.0
        assert t.min_experiences == 10

    def test_health_check_returns_dict(self):
        s = EvolutionScheduler()
        hc = s.health_check()
        assert isinstance(hc, dict)
        assert hc.get("domain") == "D-Genesis"

    def test_auto_start(self):
        s = EvolutionScheduler(check_interval_seconds=0.05, auto_start=True)
        assert s.is_running
        s.stop()

    def test_experience_count_zero_without_orchestrator(self):
        s = EvolutionScheduler()
        assert s._get_experience_count() == 0

    def test_experience_count_from_buffer(self):
        mock_orch = MagicMock()
        mock_orch.rl_engine = MagicMock()
        mock_orch.rl_engine._experience_buffer = list(range(42))
        s = EvolutionScheduler(learning_orchestrator=mock_orch)
        assert s._get_experience_count() == 42

    def test_stop_idempotent(self):
        s = EvolutionScheduler(check_interval_seconds=0.05)
        s.start()
        s.stop()
        s.stop()  # second stop must not crash

    def test_stats_keys_present(self):
        s = EvolutionScheduler()
        expected = {"checks", "trainings", "distillations", "errors"}
        assert expected.issubset(s._stats.keys())
