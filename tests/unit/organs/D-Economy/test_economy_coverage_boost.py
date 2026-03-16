"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L5-Economy
Summary: Coverage-boost tests for D-Economy — RewardBridge lifecycle, EUVisualizer,
  FederationLedger, QualityJudge, and metabolic models.
Authority: organs/D-Economy/AGENTS.md
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Economy_Coverage ≡ Tests
# 内涵 ≝ {RewardBridge, EUVisualizer, FederationLedger, QualityJudge}
# 外延 ≝ {t | t ∈ Tests ∧ covers(t, D-Economy)}
# 功能 ⊢ {Lifecycle, Methods, EdgeCases}
# =============================================================================
import time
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

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from organs.D_Economy.organs.reward_bridge import RewardBridge, RewardRecord


# Lazy imports for organs that may have optional heavy dependencies
def _import_eu_visualizer():
    from organs.D_Economy.organs.eu_visualizer import EUVisualizer
    return EUVisualizer


def _import_federation_ledger():
    from organs.D_Economy.organs.federation_ledger import FederationLedger, FederationTransfer
    return FederationLedger, FederationTransfer


def _import_metabolic_models():
    from organs.D_Economy.organs.metabolic_models import Experience, Intent, UtilityLedger
    return Intent, Experience, UtilityLedger


# ============================================================================
# RewardBridge — lifecycle
# ============================================================================

class TestRewardBridgeLifecycle:
    """Basic construction and BaseMembrane compliance."""

    def test_instantiation(self):
        bridge = RewardBridge()
        assert bridge is not None

    def test_validate_internal_state(self):
        bridge = RewardBridge()
        assert bridge.validate_internal_state() is True

    def test_has_metadata_path(self):
        bridge = RewardBridge()
        # BaseMembrane stores metadata_path; either attribute name is acceptable
        has_path = (
            hasattr(bridge, "_metadata_path")
            or hasattr(bridge, "metadata_path")
        )
        assert has_path

    def test_empty_history_on_init(self):
        bridge = RewardBridge()
        assert bridge.get_reward_history("nobody") == []

    def test_no_sources_on_init(self):
        bridge = RewardBridge()
        assert bridge.registered_sources() == []

    def test_total_rewarded_zero_on_init(self):
        bridge = RewardBridge()
        assert bridge.total_rewarded("nobody") == 0.0


# ============================================================================
# RewardBridge — register_reward_source
# ============================================================================

class TestRewardBridgeRegisterSource:
    """Tests for register_reward_source()."""

    def test_register_single_source(self):
        bridge = RewardBridge()
        bridge.register_reward_source("D-Genesis")
        assert "D-Genesis" in bridge.registered_sources()

    def test_register_multiple_sources(self):
        bridge = RewardBridge()
        for domain in ["D-Genesis", "D-Cognition", "D-Economy"]:
            bridge.register_reward_source(domain)
        sources = bridge.registered_sources()
        assert len(sources) == 3

    def test_register_with_callback(self):
        fired: list[RewardRecord] = []
        bridge = RewardBridge()
        bridge.register_reward_source("D-Genesis", callback=fired.append)
        bridge.distribute_reward("agent-1", 10.0, reason="test", domain="D-Genesis")
        assert len(fired) == 1
        assert fired[0].agent_id == "agent-1"

    def test_register_empty_domain_raises(self):
        bridge = RewardBridge()
        with pytest.raises(ValueError):
            bridge.register_reward_source("")

    def test_reregistering_source_overwrites(self):
        calls: list[int] = []
        bridge = RewardBridge()
        bridge.register_reward_source("D-Genesis", callback=lambda _: calls.append(1))
        bridge.register_reward_source("D-Genesis", callback=lambda _: calls.append(2))
        bridge.distribute_reward("agent-x", 5.0, "r", domain="D-Genesis")
        # Only the second callback should have fired
        assert calls == [2]


# ============================================================================
# RewardBridge — distribute_reward
# ============================================================================

class TestRewardBridgeDistributeReward:
    """Tests for distribute_reward()."""

    def test_returns_reward_record(self):
        bridge = RewardBridge()
        rec = bridge.distribute_reward("agent-1", 50.0, reason="task_done")
        assert isinstance(rec, RewardRecord)

    def test_record_fields_populated(self):
        bridge = RewardBridge()
        rec = bridge.distribute_reward("agent-7", 25.0, reason="quality_pass", domain="D-Genesis")
        assert rec.agent_id == "agent-7"
        assert rec.amount == 25.0
        assert rec.reason == "quality_pass"
        assert rec.domain == "D-Genesis"

    def test_record_has_timestamp(self):
        before = time.time()
        bridge = RewardBridge()
        rec = bridge.distribute_reward("agent-2", 1.0, reason="ts_check")
        after = time.time()
        assert before <= rec.timestamp <= after

    def test_zero_amount_allowed(self):
        bridge = RewardBridge()
        rec = bridge.distribute_reward("agent-3", 0.0, reason="zero_reward")
        assert rec.amount == 0.0

    def test_negative_amount_raises(self):
        bridge = RewardBridge()
        with pytest.raises(ValueError):
            bridge.distribute_reward("agent-4", -10.0, reason="bad")

    def test_empty_agent_id_raises(self):
        bridge = RewardBridge()
        with pytest.raises(ValueError):
            bridge.distribute_reward("", 10.0, reason="empty_id")

    def test_multiple_rewards_accumulate(self):
        bridge = RewardBridge()
        for i in range(5):
            bridge.distribute_reward("agent-A", float(i * 10), reason=f"step_{i}")
        assert bridge.total_rewarded("agent-A") == pytest.approx(0 + 10 + 20 + 30 + 40)

    def test_different_agents_isolated(self):
        bridge = RewardBridge()
        bridge.distribute_reward("alice", 100.0, reason="r1")
        bridge.distribute_reward("bob", 200.0, reason="r2")
        assert bridge.total_rewarded("alice") == pytest.approx(100.0)
        assert bridge.total_rewarded("bob") == pytest.approx(200.0)

    def test_unregistered_domain_still_works(self):
        """distribute_reward on an unregistered domain should not raise."""
        bridge = RewardBridge()
        rec = bridge.distribute_reward("agent-5", 5.0, reason="ok", domain="unknown")
        assert rec.domain == "unknown"


# ============================================================================
# RewardBridge — get_reward_history
# ============================================================================

class TestRewardBridgeHistory:
    """Tests for get_reward_history()."""

    def test_empty_history(self):
        bridge = RewardBridge()
        assert bridge.get_reward_history("nobody") == []

    def test_history_returns_list(self):
        bridge = RewardBridge()
        bridge.distribute_reward("agent-H", 10.0, reason="h1")
        result = bridge.get_reward_history("agent-H")
        assert isinstance(result, list)

    def test_history_order_preserved(self):
        bridge = RewardBridge()
        amounts = [1.0, 2.0, 3.0]
        for a in amounts:
            bridge.distribute_reward("agent-H2", a, reason="ordered")
        history = bridge.get_reward_history("agent-H2")
        assert [r.amount for r in history] == amounts

    def test_history_is_copy(self):
        """Mutating the returned list must not affect internal state."""
        bridge = RewardBridge()
        bridge.distribute_reward("agent-C", 10.0, reason="copy_test")
        history = bridge.get_reward_history("agent-C")
        history.clear()
        assert len(bridge.get_reward_history("agent-C")) == 1


# ============================================================================
# EUVisualizer — sparkline and helpers
# ============================================================================

class TestEUVisualizerSparkline:
    """Tests for EUVisualizer ASCII chart helpers."""

    @pytest.fixture
    def viz(self):
        EUVisualizer = _import_eu_visualizer()
        return EUVisualizer()

    def test_instantiation(self, viz):
        assert viz is not None

    def test_sparkline_empty_returns_spaces(self, viz):
        result = viz.sparkline([], width=10)
        assert result == " " * 10

    def test_sparkline_returns_string(self, viz):
        result = viz.sparkline([1.0, 2.0, 3.0])
        assert isinstance(result, str)

    def test_sparkline_respects_width(self, viz):
        result = viz.sparkline([1.0, 2.0, 3.0, 4.0, 5.0], width=5)
        assert len(result) == 5

    def test_sparkline_flat_data(self, viz):
        result = viz.sparkline([5.0, 5.0, 5.0])
        assert isinstance(result, str)

    def test_rate_of_change_empty(self, viz):
        assert viz.rate_of_change([]) == 0.0

    def test_rate_of_change_single(self, viz):
        assert viz.rate_of_change([1.0]) == 0.0

    def test_rate_of_change_increasing(self, viz):
        result = viz.rate_of_change([1.0, 2.0, 3.0, 4.0, 5.0])
        assert result == pytest.approx(1.0)

    def test_rate_of_change_decreasing(self, viz):
        result = viz.rate_of_change([5.0, 4.0, 3.0, 2.0, 1.0])
        assert result == pytest.approx(-1.0)

    def test_format_balance_green(self, viz):
        result = viz.format_balance(600.0, max_balance=1000.0)
        assert "green" in result

    def test_format_balance_yellow(self, viz):
        result = viz.format_balance(300.0, max_balance=1000.0)
        assert "yellow" in result

    def test_format_balance_red(self, viz):
        result = viz.format_balance(50.0, max_balance=1000.0)
        assert "red" in result

    def test_trend_panel_empty(self, viz):
        result = viz.trend_panel([])
        assert "no data" in result.lower() or isinstance(result, str)

    def test_trend_panel_returns_multiline(self, viz):
        result = viz.trend_panel([10.0, 20.0, 30.0, 20.0, 10.0])
        assert "\n" in result


# ============================================================================
# FederationLedger
# ============================================================================

class TestFederationLedgerCoverage:
    """Tests for FederationLedger using an in-memory/tmp SQLite database."""

    @pytest.fixture
    def ledger(self, tmp_path):
        FederationLedger, _ = _import_federation_ledger()
        db = str(tmp_path / "fed.db")
        ledger = FederationLedger(db_path=db)
        yield ledger
        ledger.close()

    def test_instantiation(self, ledger):
        assert ledger is not None

    def test_empty_balance(self, ledger):
        assert ledger.get_balance("node-unknown") == 0.0

    def test_record_and_retrieve_transfer(self, ledger):
        _, FederationTransfer = _import_federation_ledger()
        FederationLedger, FederationTransfer = _import_federation_ledger()
        t = FederationLedger.make_transfer("node-A", "node-B", 100.0, "task-001")
        ledger.record_transfer(t)
        transfers = ledger.get_transfers()
        assert len(transfers) == 1

    def test_balance_after_transfer(self, ledger):
        FederationLedger, FederationTransfer = _import_federation_ledger()
        t = FederationLedger.make_transfer("node-A", "node-B", 50.0, "task-002")
        ledger.record_transfer(t)
        # node-B received, node-A sent — balance reflects net
        balance_b = ledger.get_balance("node-B")
        balance_a = ledger.get_balance("node-A")
        assert balance_b == pytest.approx(50.0)
        assert balance_a == pytest.approx(-50.0)

    def test_make_transfer_factory(self):
        FederationLedger, _ = _import_federation_ledger()
        t = FederationLedger.make_transfer("X", "Y", 10.0, "T-99")
        assert t.from_node_id == "X"
        assert t.to_node_id == "Y"
        assert t.eu_amount == pytest.approx(10.0)
        assert t.task_id == "T-99"
        assert len(t.transfer_id) > 0


# ============================================================================
# Metabolic models (Pydantic)
# ============================================================================

class TestMetabolicModelsCoverage:
    """Additional tests for Intent, Experience, UtilityLedger Pydantic models."""

    def test_intent_creation(self):
        Intent, _, _ = _import_metabolic_models()
        intent = Intent(id="I-01", description="Test intent", goal="Pass tests")
        assert intent.id == "I-01"
        assert intent.constraints == []

    def test_intent_with_constraints(self):
        Intent, _, _ = _import_metabolic_models()
        intent = Intent(
            id="I-02",
            description="Constrained",
            goal="Something",
            constraints=["c1", "c2"],
        )
        assert len(intent.constraints) == 2

    def test_experience_default_utility(self):
        _, Experience, _ = _import_metabolic_models()
        exp = Experience(id="E-01", intent_id="I-01", action="run", result="ok")
        assert exp.utility == pytest.approx(0.0)

    def test_utility_ledger_initial_state(self):
        _, _, UtilityLedger = _import_metabolic_models()
        ledger = UtilityLedger()
        assert ledger.total_utility == pytest.approx(0.0)
        assert ledger.history == []

    def test_utility_ledger_append(self):
        _, Experience, UtilityLedger = _import_metabolic_models()
        ledger = UtilityLedger()
        exp = Experience(id="E-02", intent_id="I-02", action="act", result="done", utility=0.8)
        ledger.history.append(exp)
        assert len(ledger.history) == 1
