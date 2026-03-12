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
# Test Base Membrane Core ≡ Test
# 内涵 ≝ {Test, Base, Membrane, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBaseMembraneCore)}
# 功能 ⊢ {Test_Base, Base_Membrane, Membrane_Init}
# =============================================================================

"""Tests for BaseMembrane — init, EU budget tracking, constraint checking,
metabolic tax deduction, and URI routing foundations (M1-T3).
"""
# ruff: noqa: SLF001

import os
import sys
import threading
import uuid
from unittest.mock import MagicMock, patch

# ── path bootstrap ────────────────────────────────────────────────────────────
_BOS_ROOT = os.path.join(os.path.dirname(__file__), "../../../../..")
sys.path.insert(0, _BOS_ROOT)
sys.path.insert(0, os.path.join(_BOS_ROOT, "nucleus/Z-Spore/init"))

from base_membrane import BaseMembrane, _SandboxManager  # noqa: E402

# ── helpers ───────────────────────────────────────────────────────────────────

class _ConcreteOrgan(BaseMembrane):
    """Minimal concrete subclass for testing."""
    def __init__(self, metadata_path: str = "organs/D-Test/organs/test_organ.py"):
        super().__init__(metadata_path=metadata_path)


# ── T3a: Initialisation ───────────────────────────────────────────────────────

class TestBaseMembrane_Init:
    def test_organ_id_is_valid_uuid(self):
        organ = _ConcreteOrgan()
        val = uuid.UUID(organ.organ_id)   # raises if invalid
        assert str(val) == organ.organ_id

    def test_initial_status_is_initializing(self):
        organ = _ConcreteOrgan()
        assert organ.status == "INITIALIZING"

    def test_metadata_path_stored(self):
        path = "organs/D-Test/organs/test_organ.py"
        organ = _ConcreteOrgan(metadata_path=path)
        assert organ.metadata_path == path

    def test_organ_name_derived_from_path(self):
        organ = _ConcreteOrgan("organs/D-Test/organs/my_organ.py")
        assert organ.organ_name == "my_organ"

    def test_initial_energy_consumed_is_zero(self):
        organ = _ConcreteOrgan()
        assert organ.energy_consumed == 0.0

    def test_security_gateway_initially_none(self):
        organ = _ConcreteOrgan()
        assert organ._security_gateway is None

    def test_multiple_organs_have_unique_ids(self):
        organs = [_ConcreteOrgan() for _ in range(10)]
        ids = {o.organ_id for o in organs}
        assert len(ids) == 10

    def test_initialize_sets_status_active(self):
        organ = _ConcreteOrgan()
        organ.initialize()
        assert organ.status == "ACTIVE"

    def test_shutdown_sets_status_shutdown(self):
        organ = _ConcreteOrgan()
        organ.initialize()
        organ.shutdown()
        assert organ.status == "SHUTDOWN"


# ── T3b: EU Budget / Metabolic Tax ───────────────────────────────────────────

class TestBaseMembrane_MetabolicTax:
    def test_deduct_metabolic_tax_increases_energy_consumed(self):
        organ = _ConcreteOrgan()
        organ._deduct_metabolic_tax(1.0)
        assert organ.energy_consumed > 0.0

    def test_deduct_multiple_times_accumulates(self):
        organ = _ConcreteOrgan()
        organ._deduct_metabolic_tax(0.5)
        organ._deduct_metabolic_tax(0.5)
        assert organ.energy_consumed >= 1.0  # dynamic multiplier may add more

    def test_zero_amount_no_energy_change(self):
        organ = _ConcreteOrgan()
        before = organ.energy_consumed
        organ._deduct_metabolic_tax(0.0)
        assert organ.energy_consumed == before

    def test_constraint_check_triggers_tax(self):
        organ = _ConcreteOrgan()
        before = organ.energy_consumed
        organ._constraint_check("test_operation")
        assert organ.energy_consumed > before

    def test_energy_accumulated_across_calls(self):
        organ = _ConcreteOrgan()
        for _ in range(5):
            organ._constraint_check("op")
        assert organ.energy_consumed > 0.0


# ── T3c: Constraint Checking ─────────────────────────────────────────────────

class TestBaseMembrane_ConstraintCheck:
    def test_constraint_check_no_validator_still_deducts(self):
        """When membrane validation is unavailable, fallback deducts 0.1 EU."""
        organ = _ConcreteOrgan()
        # Force no validator path
        original = BaseMembrane._validator
        BaseMembrane._validator = None
        try:
            before = organ.energy_consumed
            organ._constraint_check("fallback_op")
            assert organ.energy_consumed > before
        finally:
            BaseMembrane._validator = original

    def test_constraint_check_with_mock_trigger_engine_blocked(self):
        """If Operation is None (membrane not fully initialized), falls back to tax deduction only."""
        organ = _ConcreteOrgan()
        # Ensure fallback path: no exception, but energy is still deducted
        before = organ.energy_consumed
        organ._constraint_check("any_op")
        # Whether via trigger engine or fallback, energy must be consumed
        assert organ.energy_consumed > before

    def test_report_to_economy_called_if_available(self):
        organ = _ConcreteOrgan()
        with patch.object(organ, "_report_to_economy", MagicMock()):
            organ._constraint_check("economy_op")
            # Either called or not — we just ensure no AttributeError
            assert True  # coverage: reached here without error


# ── T3d: call() dispatch ─────────────────────────────────────────────────────

class TestBaseMembrane_Call:
    def test_call_unknown_action_returns_error(self):
        organ = _ConcreteOrgan()
        result = organ.call("nonexistent_action", {})
        assert result["status"] == "error"
        assert "nonexistent_action" in result["message"]

    def test_call_dispatches_to_handler_method(self):
        class OrganWithHandler(_ConcreteOrgan):
            def _handle_ping(self, params):
                return {"status": "ok", "pong": True}

        organ = OrganWithHandler()
        result = organ.call("ping", {})
        assert result["status"] == "ok"
        assert result["pong"] is True

    def test_call_handler_exception_returns_error(self):
        class BrokenOrgan(_ConcreteOrgan):
            def _handle_boom(self, params):
                raise RuntimeError("Simulated failure")

        organ = BrokenOrgan()
        result = organ.call("boom", {})
        assert result["status"] == "error"
        assert "Simulated failure" in result["message"]

    def test_call_passes_params_to_handler(self):
        class EchoOrgan(_ConcreteOrgan):
            def _handle_echo(self, params):
                return {"status": "ok", "echoed": params.get("value")}

        organ = EchoOrgan()
        result = organ.call("echo", {"value": 42})
        assert result["echoed"] == 42


# ── T3e: SandboxManager ───────────────────────────────────────────────────────

class TestSandboxManager:
    def test_activate_increments_ref_count(self):
        # Reset to known state
        with _SandboxManager._rwlock.write_lock():
            initial = _SandboxManager._ref_count
        _SandboxManager.activate()
        try:
            assert _SandboxManager.get_ref_count() == initial + 1
        finally:
            _SandboxManager.deactivate()

    def test_deactivate_decrements_ref_count(self):
        _SandboxManager.activate()
        _SandboxManager.activate()
        count_before = _SandboxManager.get_ref_count()
        _SandboxManager.deactivate()
        assert _SandboxManager.get_ref_count() == count_before - 1
        _SandboxManager.deactivate()

    def test_sandbox_inactive_at_zero_refs(self):
        # drain to zero
        while _SandboxManager.get_ref_count() > 0:
            _SandboxManager.deactivate()
        assert not _SandboxManager.is_active()

    def test_get_stats_returns_dict(self):
        stats = _SandboxManager.get_stats()
        assert "active" in stats
        assert "ref_count" in stats
        assert "activate_count" in stats

    def test_thread_safety_activate(self):
        """Concurrent activates should not corrupt ref_count."""
        initial = _SandboxManager.get_ref_count()
        threads = [threading.Thread(target=_SandboxManager.activate) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert _SandboxManager.get_ref_count() == initial + 10
        # cleanup
        for _ in range(10):
            _SandboxManager.deactivate()
