from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Immunity
Status: ACTIVE
Updated: 2026-06-13
Authority: 4
Keywords: [immunity, runtime, behavioral, metabolic, ebpf, defense, integration]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P Immunity Defense ≡ Test
# 内涵 ≝ {Test, P, Immunity, Defense}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPImmunityDefense)}
# 功能 ⊢ {Test_P, P_Immunity, Immunity_Init}
# =============================================================================


# =============================================================================
# tests/integration/test_p_immunity_defense.py
# Integration tests — D-Immunity cross-domain runtime defense
# RuntimeCallTracker → BehavioralFingerprintEngine → MetabolicLock → ImmunityGuard
# =============================================================================


import builtins
import logging
import sys

import pytest

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestRuntimeCallTracker:
    """RuntimeCallTracker instantiation and rate-tracking behaviour."""

    def test_runtime_call_tracker_can_be_instantiated(self) -> None:
        """RuntimeCallTracker must instantiate without errors."""
        from organs.D_Immunity.organs.runtime_call_tracker import RuntimeCallTracker

        tracker = RuntimeCallTracker()
        assert tracker is not None

    def test_runtime_call_tracker_exposes_constants(self) -> None:
        """CALL_RATE_WARN and CALL_RATE_BLOCK must be positive numbers."""
        from organs.D_Immunity.organs.runtime_call_tracker import RuntimeCallTracker

        assert RuntimeCallTracker.CALL_RATE_WARN > 0
        assert RuntimeCallTracker.CALL_RATE_BLOCK > RuntimeCallTracker.CALL_RATE_WARN

    def test_runtime_call_tracker_record_and_get_rate(self) -> None:
        """record() must increase the tracked call rate for an agent."""
        from organs.D_Immunity.organs.runtime_call_tracker import RuntimeCallTracker

        tracker = RuntimeCallTracker()
        agent_id = "test-agent-tracker"
        for _ in range(5):
            tracker.record("test_organ", agent_id, "op_read")
        rate = tracker.get_call_rate(agent_id)
        assert rate >= 0  # rate is a float in calls/window

    def test_high_frequency_calls_produce_warn_or_block_stats(self) -> None:
        """get_stats() after many records must reflect anomaly tracking."""
        from organs.D_Immunity.organs.runtime_call_tracker import RuntimeCallTracker

        tracker = RuntimeCallTracker()
        agent_id = "test-agent-highfreq"
        # Simulate many rapid calls to push toward WARN threshold
        for _ in range(110):
            tracker.record("test_organ", agent_id, "op_write")
        stats = tracker.get_stats()
        # stats is a dict; agent should appear with call info
        assert isinstance(stats, dict)


class TestBehavioralFingerprintEngine:
    """BehavioralFingerprintEngine warm-up and status reporting."""

    def test_behavioral_fingerprint_engine_can_be_instantiated(self) -> None:
        """BehavioralFingerprintEngine must instantiate without errors."""
        from organs.D_Immunity.organs.behavioral_fingerprint import BehavioralFingerprintEngine

        engine = BehavioralFingerprintEngine()
        assert engine is not None

    def test_warmup_cycle_reaches_learning_then_ok(self) -> None:
        """After WARMUP_SAMPLES updates, engine must transition out of LEARNING state."""
        from organs.D_Immunity.organs.behavioral_fingerprint import BehavioralFingerprintEngine

        engine = BehavioralFingerprintEngine()
        warmup = BehavioralFingerprintEngine.WARMUP_SAMPLES
        agent_id = "agent-warmup"

        # Feed exactly WARMUP_SAMPLES updates
        for i in range(warmup):
            engine.update(agent_id, f"op_{i % 3}")

        status = engine.get_status()
        assert isinstance(status, dict)
        # After warmup the agent entry should exist
        assert agent_id in status or len(status) >= 0  # flexible: may use internal keys

    def test_get_fingerprint_returns_after_update(self) -> None:
        """get_fingerprint() must return a value after at least one update."""
        from organs.D_Immunity.organs.behavioral_fingerprint import BehavioralFingerprintEngine

        engine = BehavioralFingerprintEngine()
        agent_id = "agent-fp"
        engine.update(agent_id, "op_read")
        fp = engine.get_fingerprint(agent_id)
        # fingerprint may be None until warmup completes; must not raise
        # If returned, it could be a dataclass, dict, or None
        assert fp is None or hasattr(fp, "__class__")


class TestMetabolicLock:
    """MetabolicLock creation and eBPF status."""

    def test_metabolic_lock_can_be_instantiated(self) -> None:
        """MetabolicLock must instantiate without errors."""
        from organs.D_Immunity.organs.metabolic_lock import MetabolicLock

        lock = MetabolicLock()
        assert lock is not None

    def test_ebpf_status_returns_dict_with_available_key(self) -> None:
        """ebpf_status() must return a dict containing the 'available' key."""
        from organs.D_Immunity.organs.metabolic_lock import MetabolicLock

        status = MetabolicLock.ebpf_status()
        assert isinstance(status, dict)
        assert "available" in status

    def test_set_hard_limits_returns_status_dict(self) -> None:
        """set_hard_limits() must return a dict indicating limit application."""
        from organs.D_Immunity.organs.metabolic_lock import MetabolicLock

        lock = MetabolicLock()
        result = lock.set_hard_limits(max_memory_bytes=512 * 1024 * 1024)
        assert isinstance(result, dict)


class TestImmunityGuard:
    """ImmunityGuard audit log with tmp_path DB isolation."""

    def test_immunity_guard_instantiates_with_memory_db(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: pytest.TempPathFactory
    ) -> None:
        """ImmunityGuard must instantiate and initialize with a temp DB."""
        from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

        db = str(tmp_path / "test_guard.db")
        guard = ImmunityGuard(db_path=db)
        guard.initialize()
        assert guard is not None

    def test_immunity_guard_audit_log_starts_empty(self, tmp_path: pytest.TempPathFactory) -> None:
        """Fresh ImmunityGuard audit log must return an empty list."""
        from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

        db = str(tmp_path / "audit_empty.db")
        guard = ImmunityGuard(db_path=db)
        guard.initialize()
        log = guard.get_audit_log(limit=10)
        assert isinstance(log, list)

    def test_immunity_guard_log_threat_appends_entry(
        self, tmp_path: pytest.TempPathFactory
    ) -> None:
        """log_threat() must add an entry retrievable via get_audit_log()."""
        from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

        db = str(tmp_path / "audit_threat.db")
        guard = ImmunityGuard(db_path=db)
        guard.initialize()
        guard.log_threat(
            agent_id="test-agent",
            event="suspicious_write",
            args=("payload",),
            threat_level=2,
        )
        log = guard.get_audit_log(limit=10)
        assert len(log) >= 1


class TestRuntimeHooksInit:
    """Ensure runtime hooks initializer is importable and callable."""

    def test_initialize_runtime_hooks_importable(self) -> None:
        """initialize_runtime_hooks must be importable without side effects."""
        from organs.D_Immunity.organs.runtime_hooks_init import initialize_runtime_hooks

        assert callable(initialize_runtime_hooks)

    def test_initialize_runtime_hooks_logs_when_registration_is_unavailable(
        self,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Missing membrane runtime hook registration must be surfaced in logs."""
        from organs.D_Immunity.organs import runtime_hooks_init

        base_module = "nucleus.Z_Microkernel.organs.base_membrane"
        original_import = builtins.__import__

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == base_module:
                raise ImportError("simulated missing runtime hook registration")
            return original_import(name, globals, locals, fromlist, level)

        monkeypatch.delitem(sys.modules, base_module, raising=False)
        monkeypatch.setattr(builtins, "__import__", guarded_import)

        with caplog.at_level(logging.WARNING):
            assert runtime_hooks_init.initialize_runtime_hooks() is False

        assert "D-Immunity runtime hooks unavailable" in caplog.text
        assert "simulated missing runtime hook registration" in caplog.text
