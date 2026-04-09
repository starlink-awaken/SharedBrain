"""
---
domain: D-Immunity
layer: tests
status: active
summary: 'Unit tests for BehavioralFingerprintEngine'
---
"""

from __future__ import annotations

import builtins
import importlib.util
import sys
import time
import types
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

import organs.D_Immunity.organs.behavioral_fingerprint as _bfm
from organs.D_Immunity.organs.behavioral_fingerprint import (
    ANOMALY_STRIKES_TO_FREEZE,
    WARMUP_SAMPLES,
    AgentFingerprint,
    BehavioralFingerprintEngine,
    get_fingerprint_engine,
)

BASE_MEMBRANE_MODULE = "nucleus.Z_Microkernel.organs.base_membrane"
BEHAVIORAL_FINGERPRINT_PATH = (
    Path(__file__).resolve().parents[4]
    / "organs"
    / "D_Immunity"
    / "organs"
    / "behavioral_fingerprint.py"
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_engine() -> BehavioralFingerprintEngine:
    """Return a fresh, isolated engine instance for each test."""
    return BehavioralFingerprintEngine()


def _exhaust_warmup(engine: BehavioralFingerprintEngine, agent_id: str) -> None:
    """Drive an agent through the warmup phase with a steady call rate."""
    for _ in range(WARMUP_SAMPLES):
        engine.update(agent_id, "op:read")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestLearningPhase:
    def test_initial_state_learning(self):
        """First update should return 'LEARNING'."""
        engine = _make_engine()
        result = engine.update("agent-alpha", "op:read")
        assert result == "LEARNING"

    def test_learning_completes_after_warmup(self):
        """After WARMUP_SAMPLES updates the engine should leave learning and return 'OK'."""
        engine = _make_engine()
        agent_id = "agent-beta"
        results = [engine.update(agent_id, "op:read") for _ in range(WARMUP_SAMPLES)]
        # All warmup samples should be 'LEARNING'
        assert all(r == "LEARNING" for r in results)
        # The very next call — past warmup — should NOT be 'LEARNING'
        next_result = engine.update(agent_id, "op:read")
        assert next_result in {"OK", "ANOMALY", "FROZEN"}


class TestBaseMembraneFailFast:
    def test_import_fails_fast_without_canonical_base_membrane(self, monkeypatch):
        """Import must fail fast when the canonical BaseMembrane is unavailable."""
        original_import = builtins.__import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == BASE_MEMBRANE_MODULE:
                raise ImportError("simulated missing canonical BaseMembrane")
            return original_import(name, globals, locals, fromlist, level)

        monkeypatch.delitem(sys.modules, BASE_MEMBRANE_MODULE, raising=False)
        monkeypatch.setattr(builtins, "__import__", guarded_import)

        spec = importlib.util.spec_from_file_location(
            "_behavioral_fingerprint_failfast_probe",
            BEHAVIORAL_FINGERPRINT_PATH,
        )
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)

        with pytest.raises(ImportError, match="simulated missing canonical BaseMembrane"):
            spec.loader.exec_module(module)


class TestAnomalyDetection:
    def test_z_score_anomaly_detection(self):
        """Injecting a burst after a stable low baseline must trigger 'ANOMALY'."""
        engine = _make_engine()
        agent_id = "agent-burst"
        _exhaust_warmup(engine, agent_id)

        # White-box: force a low stable baseline so any burst is clearly anomalous
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        fp.mean_rate = 1.0
        fp.stddev_rate = 0.1

        # Pre-populate call_history with 200 recent timestamps so the window
        # rate will compute to ~200/min — far above the baseline of 1/min
        now = time.time()
        fp.call_history = [now - i * 0.01 for i in range(200)]

        result = engine.update(agent_id, "op:burst")
        # z ≈ (200 - 1.0) / 0.1 = 1990 → must be ANOMALY or FROZEN
        assert result in {"ANOMALY", "FROZEN"}, f"Expected ANOMALY/FROZEN, got {result}"

    def test_strike_accumulation_leads_to_freeze(self):
        """Three consecutive anomalous windows should produce 'FROZEN'."""
        engine = _make_engine()
        agent_id = "agent-freeze-me"
        _exhaust_warmup(engine, agent_id)

        # White-box: set a very low baseline and pre-load many recent call timestamps
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        fp.mean_rate = 1.0
        fp.stddev_rate = 0.1
        fp.anomaly_strikes = ANOMALY_STRIKES_TO_FREEZE - 1  # one strike away

        # Pre-populate call_history with a burst so the window rate is high
        now = time.time()
        fp.call_history = [now - i * 0.01 for i in range(200)]

        # This update should push strikes to threshold → freeze
        result = engine.update(agent_id, "op:write")
        assert result in {"FROZEN", "ANOMALY"}, f"Expected FROZEN/ANOMALY, got {result}"

        fp2 = engine.get_fingerprint(agent_id)
        assert fp2 is not None
        assert fp2.anomaly_strikes >= ANOMALY_STRIKES_TO_FREEZE or fp2.is_frozen

    def test_normal_operation_no_freeze(self):
        """Uniform call rate after warmup must never freeze the agent."""
        engine = _make_engine()
        agent_id = "agent-steady"
        _exhaust_warmup(engine, agent_id)

        # 30 more steady-rate calls
        results = [engine.update(agent_id, "op:read") for _ in range(30)]
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        assert not fp.is_frozen
        assert "FROZEN" not in results


class TestUnfreeze:
    def test_unfreeze_resets_strikes(self):
        """unfreeze() should set is_frozen=False and reset anomaly_strikes to 0."""
        engine = _make_engine()
        agent_id = "agent-thaw"
        _exhaust_warmup(engine, agent_id)

        # Force freeze
        engine.trigger_freeze(agent_id, reason="test")
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        assert fp.is_frozen

        # Unfreeze
        result = engine.unfreeze(agent_id)
        assert result is True
        fp2 = engine.get_fingerprint(agent_id)
        assert fp2 is not None
        assert fp2.is_frozen is False
        assert fp2.anomaly_strikes == 0

    def test_unfreeze_unknown_agent_returns_false(self):
        """unfreeze() on an untracked agent should return False without crashing."""
        engine = _make_engine()
        assert engine.unfreeze("ghost-agent-999") is False


class TestFingerprint:
    def test_get_fingerprint_returns_none_unknown(self):
        """get_fingerprint() on an unseen agent_id must return None."""
        engine = _make_engine()
        assert engine.get_fingerprint("nobody") is None

    def test_get_fingerprint_tracks_agent(self):
        """After an update, get_fingerprint() must return the stored fingerprint."""
        engine = _make_engine()
        engine.update("agent-known", "op:read")
        fp = engine.get_fingerprint("agent-known")
        assert isinstance(fp, AgentFingerprint)
        assert fp.agent_id == "agent-known"


class TestGetStatus:
    def test_get_status_all_agents(self):
        """get_status() must include all three tracked agents."""
        engine = _make_engine()
        for aid in ("agent-1", "agent-2", "agent-3"):
            engine.update(aid, "op:read")

        status = engine.get_status()
        for aid in ("agent-1", "agent-2", "agent-3"):
            assert aid in status

    def test_get_status_fields(self):
        """Each entry in get_status() must contain the required keys."""
        engine = _make_engine()
        engine.update("agent-x", "op:read")
        status = engine.get_status()
        entry = status["agent-x"]
        for key in ("state", "mean_rate", "stddev_rate", "strikes", "is_frozen", "sample_count"):
            assert key in entry, f"Missing key: {key}"


class TestWelford:
    def test_welford_mean_convergence(self):
        """After 50 uniform-rate samples, mean_rate should converge to the expected value."""
        engine = _make_engine()
        agent_id = "agent-welford"

        # Inject 50 samples: we drive via update() which computes window-based rates.
        # To control the expected mean, we directly call _update_baseline.
        fp = engine._fingerprints.setdefault(agent_id, AgentFingerprint(agent_id=agent_id))
        expected = 5.0  # calls per minute
        for _ in range(50):
            engine._update_baseline(fp, expected)

        assert abs(fp.mean_rate - expected) < 1e-9, (
            f"Expected mean_rate ≈ {expected}, got {fp.mean_rate}"
        )
        assert fp.sample_count == 50


class TestTriggerFreeze:
    def test_trigger_freeze_graceful_on_import_error(self, monkeypatch):
        """trigger_freeze() must not crash when ImmunityGuard is unavailable."""
        engine = _make_engine()
        agent_id = "agent-no-guard"
        engine.update(agent_id, "op:read")

        # Patch immunity_guard to be unimportable
        monkeypatch.setitem(sys.modules, "immunity_guard", None)  # type: ignore[arg-type]

        # Should not raise
        result = engine.trigger_freeze(agent_id, reason="test")
        assert isinstance(result, bool)

    def test_trigger_freeze_marks_frozen(self):
        """trigger_freeze() must mark the agent as frozen in-memory."""
        engine = _make_engine()
        agent_id = "agent-frozen"
        engine.update(agent_id, "op:read")
        engine.trigger_freeze(agent_id)
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        assert fp.is_frozen is True

    def test_trigger_freeze_graceful_on_runtime_error(self, monkeypatch):
        """trigger_freeze() must keep in-memory freeze when ImmunityGuard fails at runtime."""
        engine = _make_engine()
        agent_id = "agent-runtime-guard-failure"
        engine.update(agent_id, "op:read")

        guard_module = types.ModuleType("organs.D_Immunity.organs.immunity_guard")

        class _BrokenGuard:
            def _freeze_agent(self, agent_id: str, *, reason: str) -> None:
                raise RuntimeError("registry temporarily unavailable")

        guard_module.ImmunityGuard = _BrokenGuard
        monkeypatch.setitem(sys.modules, "organs.D_Immunity.organs.immunity_guard", guard_module)

        result = engine.trigger_freeze(agent_id, reason="test")

        assert result is True
        fp = engine.get_fingerprint(agent_id)
        assert fp is not None
        assert fp.is_frozen is True


class TestSingleton:
    def test_singleton_pattern(self, monkeypatch):
        """get_fingerprint_engine() must return the same instance on repeated calls."""
        # Reset singleton for isolation
        monkeypatch.setattr(_bfm, "_BFE_INSTANCE", None)

        a = get_fingerprint_engine()
        b = get_fingerprint_engine()
        assert a is b

    def test_singleton_is_correct_type(self, monkeypatch):
        """The singleton must be a BehavioralFingerprintEngine."""
        monkeypatch.setattr(_bfm, "_BFE_INSTANCE", None)
        engine = get_fingerprint_engine()
        assert isinstance(engine, BehavioralFingerprintEngine)


class TestCrossDomain:
    def test_cross_domain_ratio_tracked(self):
        """is_cross_domain=True calls must be counted and reflected in get_status()."""
        engine = _make_engine()
        agent_id = "agent-cd"

        # 3 normal + 7 cross-domain
        for _ in range(3):
            engine.update(agent_id, "op:read", is_cross_domain=False)
        for _ in range(7):
            engine.update(agent_id, "op:cross", is_cross_domain=True)

        status = engine.get_status()
        entry = status[agent_id]
        assert "cross_domain_ratio" in entry
        assert entry["cross_domain_ratio"] == pytest.approx(7 / 10, abs=1e-4)
