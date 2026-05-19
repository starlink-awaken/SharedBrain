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
# Test Pulse Engine ≡ Test
# 内涵 ≝ {Test, Pulse, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPulseEngine)}
# 功能 ⊢ {Test_Pulse, Pulse_Engine, Engine_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import time

import pytest

from nucleus.Z_Microkernel.organs.pulse_engine import PulseEngine, PulseEvent


@pytest.fixture()
def engine():
    eng = PulseEngine.__new__(PulseEngine)
    eng._history = {}
    eng._registered = set()
    return eng


# ------------------------------------------------------------------
# Registration / emit
# ------------------------------------------------------------------

class TestRegistrationEmit:
    def test_register_source(self, engine):
        engine.register_source("cpu")
        assert "cpu" in engine._registered

    def test_emit_auto_registers(self, engine):
        engine.emit_pulse("gpu", {"load": 80})
        assert "gpu" in engine._registered

    def test_emit_records_pulse(self, engine):
        engine.emit_pulse("cpu", {"temp": 55})
        pulse = engine.get_latest_pulse("cpu")
        assert pulse is not None
        assert pulse.metrics == {"temp": 55}


# ------------------------------------------------------------------
# Query
# ------------------------------------------------------------------

class TestQuery:
    def test_get_latest_pulse_specific(self, engine):
        engine.emit_pulse("cpu", {"v": 1})
        engine.emit_pulse("cpu", {"v": 2})
        latest = engine.get_latest_pulse("cpu")
        assert latest.metrics == {"v": 2}

    def test_get_latest_pulse_global(self, engine):
        engine.emit_pulse("cpu", {"v": 1})
        time.sleep(0.01)
        engine.emit_pulse("gpu", {"v": 2})
        latest = engine.get_latest_pulse()
        assert latest.source == "gpu"

    def test_get_latest_pulse_none(self, engine):
        assert engine.get_latest_pulse("nope") is None

    def test_get_pulse_history(self, engine):
        for i in range(15):
            engine.emit_pulse("cpu", {"i": i})
        history = engine.get_pulse_history("cpu", count=5)
        assert len(history) == 5
        assert history[-1].metrics == {"i": 14}

    def test_get_system_health(self, engine):
        engine.register_source("cpu")
        engine.emit_pulse("cpu", {}, health="degraded")
        engine.register_source("gpu")
        health = engine.get_system_health()
        assert health["cpu"] == "degraded"
        assert health["gpu"] == "unknown"


# ------------------------------------------------------------------
# Liveness
# ------------------------------------------------------------------

class TestLiveness:
    def test_check_liveness_alive(self, engine):
        engine.emit_pulse("cpu", {})
        assert engine.check_liveness("cpu", max_age_seconds=5) is True

    def test_check_liveness_dead(self, engine):
        pe = PulseEvent(
            timestamp=time.time() - 100, source="cpu", metrics={}
        )
        engine._history.setdefault("cpu", []).append(pe)
        engine._registered.add("cpu")
        assert engine.check_liveness("cpu", max_age_seconds=5) is False

    def test_check_liveness_no_pulse(self, engine):
        assert engine.check_liveness("cpu") is False

    def test_get_stale_sources(self, engine):
        engine.register_source("cpu")
        engine.register_source("gpu")
        engine.emit_pulse("cpu", {})
        stale = engine.get_stale_sources(max_age_seconds=5)
        assert stale == ["gpu"]
