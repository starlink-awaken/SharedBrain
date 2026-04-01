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
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metabolic Model ≡ Test
# 内涵 ≝ {Test, Metabolic, Model}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestMetabolicModel)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Model, Model_Init}
# =============================================================================

"""
Unit tests for D-Economy metabolic models:
  - metabolic_models.py  : Intent, Experience, UtilityLedger (Pydantic)
  - nectar_engine.py     : NectarEngine five-factor reward formula
  - metabolism.py        : MetabolicMonitor construction / lifecycle

Run from repo root:
    python3 -m pytest tests/unit/organs/D-Economy/test_metabolic_model.py -v
"""

import importlib.util
from dataclasses import dataclass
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

# ── imports ───────────────────────────────────────────────────────────────────
from organs.D_Economy.organs.metabolic_models import Experience, Intent, UtilityLedger


# Minimal stub for TaskResult so we don't need the full nucleus import tree
# in every test; mirrors the real dataclass fields exactly.
@dataclass
class _TaskResult:
    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0
    error: str = ""


# ── Intent tests ──────────────────────────────────────────────────────────────


class TestIntent:
    """Pydantic Intent model validation tests."""

    def test_intent_requires_id_description_goal(self):
        """Intent must accept id, description, goal."""
        intent = Intent(id="INT-001", description="Write tests", goal="coverage")
        assert intent.id == "INT-001"
        assert intent.description == "Write tests"
        assert intent.goal == "coverage"

    def test_intent_constraints_defaults_to_empty_list(self):
        """Constraints field defaults to []."""
        intent = Intent(id="INT-002", description="task", goal="done")
        assert intent.constraints == []

    def test_intent_accepts_constraint_list(self):
        """Constraints field accepts a non-empty list."""
        intent = Intent(
            id="INT-003",
            description="bounded task",
            goal="done",
            constraints=["no_network", "read_only"],
        )
        assert len(intent.constraints) == 2
        assert "no_network" in intent.constraints

    def test_intent_created_at_is_positive_float(self):
        """created_at should be a positive epoch timestamp."""
        intent = Intent(id="INT-004", description="ts check", goal="ts")
        assert isinstance(intent.created_at, float)
        assert intent.created_at > 0

    def test_intent_pydantic_validates_types(self):
        """Pydantic should reject a non-string id."""
        from pydantic import ValidationError

        with pytest.raises(ValidationError):
            # id must be a str; passing an int should raise ValidationError
            Intent(id=123, description=456, goal=None)  # type: ignore[arg-type]


# ── Experience tests ──────────────────────────────────────────────────────────


class TestExperience:
    """Pydantic Experience model validation tests."""

    def test_experience_stores_intent_reference(self):
        """Experience must link back to an Intent via intent_id."""
        exp = Experience(id="EXP-001", intent_id="INT-001", action="search", result="found it")
        assert exp.intent_id == "INT-001"

    def test_experience_utility_defaults_to_zero(self):
        """Utility score defaults to 0.0."""
        exp = Experience(id="EXP-002", intent_id="INT-001", action="nop", result="")
        assert exp.utility == 0.0

    def test_experience_utility_accepts_valid_range(self):
        """Utility accepts any float; domain callers enforce [0, 1]."""
        exp = Experience(id="EXP-003", intent_id="INT-001", action="work", result="done")
        exp.utility = 0.85
        assert exp.utility == 0.85

    def test_experience_duration_ms_defaults_to_zero(self):
        """duration_ms defaults to 0.0."""
        exp = Experience(id="EXP-004", intent_id="INT-001", action="ping", result="pong")
        assert exp.duration_ms == 0.0

    def test_experience_created_at_is_positive(self):
        """created_at auto-populated as positive epoch float."""
        exp = Experience(id="EXP-005", intent_id="INT-001", action="x", result="y")
        assert exp.created_at > 0


# ── UtilityLedger tests ───────────────────────────────────────────────────────


class TestUtilityLedger:
    """Pydantic UtilityLedger aggregation tests."""

    def test_utility_ledger_starts_with_zero_total(self):
        """total_utility defaults to 0.0."""
        ledger = UtilityLedger()
        assert ledger.total_utility == 0.0

    def test_utility_ledger_history_starts_empty(self):
        """History list defaults to []."""
        ledger = UtilityLedger()
        assert ledger.history == []

    def test_utility_ledger_accepts_experience_entries(self):
        """Appending Experience to history works correctly."""
        ledger = UtilityLedger()
        exp = Experience(id="EXP-X", intent_id="INT-X", action="run", result="ok", utility=0.9)
        ledger.history.append(exp)
        ledger.total_utility += exp.utility
        assert len(ledger.history) == 1
        assert ledger.total_utility == pytest.approx(0.9)

    def test_utility_ledger_accumulates_multiple_entries(self):
        """Total utility accumulates across multiple experiences."""
        ledger = UtilityLedger()
        scores = [0.5, 0.7, 0.9]
        for i, score in enumerate(scores):
            exp = Experience(
                id=f"EXP-{i}",
                intent_id="INT-0",
                action="step",
                result="ok",
                utility=score,
            )
            ledger.history.append(exp)
            ledger.total_utility += score

        assert len(ledger.history) == 3
        assert ledger.total_utility == pytest.approx(sum(scores))


# ── NectarEngine tests ────────────────────────────────────────────────────────


class TestNectarEngine:
    """NectarEngine five-factor reward formula tests."""

    @pytest.fixture
    def engine(self):
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        eng = NectarEngine()
        eng.reset_session()
        return eng

    def _result(self, quality=0.8, eu_consumed=5.0, output="A well structured result."):
        return _TaskResult(
            task_id="T-1",
            worker_id="W-1",
            success=True,
            output=output,
            eu_consumed=eu_consumed,
            quality_score=quality,
        )

    def test_calculate_reward_returns_positive_float(self, engine):
        """Good quality task should yield a positive nectar reward."""
        reward = engine.calculate_reward(self._result(), task_budget=20.0)
        assert isinstance(reward, float)
        assert reward > 0.0

    def test_low_quality_yields_zero_reward(self, engine):
        """quality_score < 0.3 must return 0.0 (quality gate)."""
        result = self._result(quality=0.2)
        reward = engine.calculate_reward(result, task_budget=20.0)
        assert reward == 0.0

    def test_excessive_eu_consumption_yields_zero(self, engine):
        """eu_consumed > budget × 2 should trigger zero-reward guard."""
        result = self._result(quality=0.9, eu_consumed=50.0)
        reward = engine.calculate_reward(result, task_budget=20.0)
        assert reward == 0.0

    def test_reward_capped_at_half_budget(self, engine):
        """Nectar reward must never exceed task_budget × 0.5."""
        result = self._result(quality=1.0, eu_consumed=1.0, output=" ".join(["word"] * 500))
        budget = 100.0
        reward = engine.calculate_reward(result, task_budget=budget)
        assert reward <= budget * 0.5 + 1e-9

    def test_calculate_reward_is_deterministic(self):
        """Same input on two identically-initialised engines yields the same reward."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        result = self._result()

        eng1 = NectarEngine()
        eng1.reset_session()
        r1 = eng1.calculate_reward(result, task_budget=20.0)

        eng2 = NectarEngine()
        eng2.reset_session()
        r2 = eng2.calculate_reward(result, task_budget=20.0)

        assert r1 == pytest.approx(r2)

    def test_session_eu_accumulates(self, engine):
        """session_eu should grow with each calculate_reward call."""
        engine.calculate_reward(self._result(eu_consumed=3.0), task_budget=10.0)
        engine.calculate_reward(self._result(eu_consumed=4.0), task_budget=10.0)
        assert engine.session_eu == pytest.approx(7.0)

    def test_conservation_ratio_enforced(self, engine):
        """Session nectar must stay ≤ session_eu × 0.70."""
        budget = 10.0
        for _ in range(10):
            r = self._result(quality=1.0, eu_consumed=1.0, output=" ".join(["word"] * 200))
            engine.calculate_reward(r, task_budget=budget)

        if engine.session_eu > 0:
            ratio = engine.session_nectar / engine.session_eu
            assert ratio <= engine.CONSERVATION_RATIO + 1e-9

    def test_distribute_raises_on_negative_nectar(self, engine):
        """distribute() must raise ValueError for negative nectar."""
        with pytest.raises(ValueError, match="≥ 0"):
            engine.distribute("worker-X", -1.0)

    def test_distribute_zero_is_noop(self, engine):
        """distribute(0.0) should be accepted silently; session_nectar unchanged."""
        before = engine.session_nectar
        engine.distribute("worker-X", 0.0)
        assert engine.session_nectar == before

    def test_reset_session_clears_accumulators(self, engine):
        """reset_session() must zero out session_nectar and session_eu."""
        engine.calculate_reward(self._result(), task_budget=20.0)
        engine.reset_session()
        assert engine.session_nectar == 0.0
        assert engine.session_eu == 0.0


# ── MetabolicMonitor construction tests ──────────────────────────────────────


class TestMetabolicMonitorConstruction:
    """MetabolicMonitor basic construction tests (no OS signals)."""

    def test_monitor_initializes_with_budget(self):
        """MetabolicMonitor stores budget and remaining_eu on init."""
        from organs.D_Economy.organs.metabolism import MetabolicMonitor

        mon = MetabolicMonitor(pid=99999, worker_id="W-TEST", budget_eu=10.0)
        assert mon.budget_eu == 10.0
        assert mon.remaining_eu == 10.0

    def test_monitor_nonexistent_pid_sets_process_none(self):
        """PID that does not exist → process attribute is None."""
        from organs.D_Economy.organs.metabolism import MetabolicMonitor

        mon = MetabolicMonitor(pid=999999999, worker_id="W-GHOST", budget_eu=5.0)
        assert mon.process is None

    def test_monitor_start_no_crash_on_missing_pid(self):
        """start() on a missing PID must not raise; logs warning instead."""
        from organs.D_Economy.organs.metabolism import MetabolicMonitor

        mon = MetabolicMonitor(pid=999999999, worker_id="W-GHOST2", budget_eu=5.0)
        mon.start()  # must not raise
        assert not mon._running

    @pytest.mark.parametrize("budget", [1.0, 10.0, 100.0, 9999.0])
    def test_monitor_accepts_various_budgets(self, budget):
        """MetabolicMonitor accepts a range of EU budget values."""
        from organs.D_Economy.organs.metabolism import MetabolicMonitor

        mon = MetabolicMonitor(pid=999999999, worker_id="W-PARAM", budget_eu=budget)
        assert mon.budget_eu == budget
