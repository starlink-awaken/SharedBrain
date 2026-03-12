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
# Test Membrane Validator Core ≡ Test
# 内涵 ≝ {Test, Membrane, Validator, Core}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneValidatorCore)}
# 功能 ⊢ {Test_Membrane, Membrane_Validator, Validator_Init}
# =============================================================================

"""Tests for MembraneValidator — spec loading, operation validation,
trigger checking, violation recording, and custom handlers (M1-T3).
"""
import os
import sys
from datetime import datetime

# ── path bootstrap ────────────────────────────────────────────────────────────
_BOS_ROOT = os.path.join(os.path.dirname(__file__), "../../../../..")
sys.path.insert(0, _BOS_ROOT)

from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator  # noqa: E402
from nucleus.Z_Spore.membrane.models import (  # noqa: E402
    Constraint,
    ConstraintType,
    MembraneSpec,
    Operation,
    ValidationResult,
)

# ── helpers ───────────────────────────────────────────────────────────────────

def _make_op(source: str = "D_Test/a", target: str = "D_Test/b",
             op_type: str = "call", payload: dict = None) -> Operation:
    return Operation(
        id="op-001",
        source=source,
        target=target,
        operation_type=op_type,
        payload=payload or {},
    )


def _make_constraint(cid: str = "c-test",
                      ctype: ConstraintType = ConstraintType.ACCESS_CONTROL,
                      rule: str = "deny_all",
                      enabled: bool = True,
                      message: str = "Test constraint") -> Constraint:
    """Helper to build a Constraint without repeating the name field."""
    return Constraint(
        id=cid,
        name=cid,          # name mirrors id for test convenience
        constraint_type=ctype,
        rule=rule,
        message=message,
        severity="error",
        enabled=enabled,
    )


def _make_spec(name: str = "test-spec", constraints: list = None) -> MembraneSpec:
    return MembraneSpec(
        name=name,
        version="1.0.0",
        authority="test",
        constraints=constraints or [],
        triggers=[],
    )


# ── T3f: Construction ─────────────────────────────────────────────────────────

class TestMembraneValidator_Init:
    def test_new_validator_has_no_specs(self):
        v = MembraneValidator()
        assert v.get_loaded_specs() == []

    def test_new_validator_has_no_violations(self):
        v = MembraneValidator()
        assert v.get_violations() == []


# ── T3g: Spec loading ────────────────────────────────────────────────────────

class TestMembraneValidator_SpecLoading:
    def test_load_from_dict_returns_membrane_spec(self):
        v = MembraneValidator()
        spec_data = {
            "name": "dict-spec",
            "version": "1.0.0",
            "authority": "test",
            "constraints": [],
            "triggers": [],
        }
        spec = v.load_membrane_spec_from_dict(spec_data)
        assert isinstance(spec, MembraneSpec)
        assert spec.name == "dict-spec"

    def test_loaded_spec_appears_in_get_loaded_specs(self):
        v = MembraneValidator()
        v.load_membrane_spec_from_dict({"name": "s1", "version": "1.0", "authority": "t",
                                         "constraints": [], "triggers": []})
        assert "s1" in v.get_loaded_specs()

    def test_load_multiple_specs(self):
        v = MembraneValidator()
        for i in range(3):
            v.load_membrane_spec_from_dict({"name": f"spec-{i}", "version": "1.0",
                                             "authority": "t", "constraints": [], "triggers": []})
        assert len(v.get_loaded_specs()) == 3

    def test_get_spec_by_name(self):
        v = MembraneValidator()
        v.load_membrane_spec_from_dict({"name": "named-spec", "version": "2.0",
                                         "authority": "t", "constraints": [], "triggers": []})
        spec = v.get_spec("named-spec")
        assert spec is not None
        assert spec.version == "2.0"

    def test_get_spec_nonexistent_returns_none(self):
        v = MembraneValidator()
        assert v.get_spec("ghost") is None


# ── T3h: Operation validation ────────────────────────────────────────────────

class TestMembraneValidator_Validation:
    def test_no_specs_allows_all_operations(self):
        v = MembraneValidator()
        result = v.validate_operation(_make_op())
        assert result.success is True

    def test_passes_with_empty_constraints(self):
        v = MembraneValidator()
        v.load_membrane_spec_from_dict({"name": "empty", "version": "1.0",
                                         "description": "", "constraints": [], "triggers": []})
        result = v.validate_operation(_make_op())
        assert result.success is True

    def test_deny_all_access_constraint_blocks_operation(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-deny", ConstraintType.ACCESS_CONTROL, "deny_all")
        spec = _make_spec("deny-spec", [constraint])
        with v._lock:
            v._specs["deny-spec"] = spec
        result = v.validate_operation(_make_op())
        assert result.success is False
        assert result.constraint_id == "c-deny"

    def test_disabled_constraint_does_not_block(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-disabled", ConstraintType.ACCESS_CONTROL, "deny_all",
                                       enabled=False)
        spec = _make_spec("dis-spec", [constraint])
        with v._lock:
            v._specs["dis-spec"] = spec
        result = v.validate_operation(_make_op())
        assert result.success is True

    def test_violation_is_recorded_after_failed_validation(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-rec", ConstraintType.ACCESS_CONTROL, "deny_all")
        with v._lock:
            v._specs["rec-spec"] = _make_spec("rec-spec", [constraint])
        v.validate_operation(_make_op())
        violations = v.get_violations()
        assert len(violations) == 1
        assert violations[0].constraint_id == "c-rec"

    def test_l4_cross_domain_dependency_constraint(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-l4", ConstraintType.DEPENDENCY, "no_direct_l4_call",
                                       message="L4 direct call forbidden")
        with v._lock:
            v._specs["dep-spec"] = _make_spec("dep-spec", [constraint])
        op = _make_op(source="D_Alpha/service", target="D_Beta/service")
        result = v.validate_operation(op)
        assert result.success is False


# ── T3i: Violation management ────────────────────────────────────────────────

class TestMembraneValidator_Violations:
    def test_clear_violations_returns_count(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-clr", ConstraintType.ACCESS_CONTROL, "deny_all")
        with v._lock:
            v._specs["clr-spec"] = _make_spec("clr-spec", [constraint])
        v.validate_operation(_make_op())
        v.validate_operation(_make_op())
        count = v.clear_violations()
        assert count == 2
        assert v.get_violations() == []

    def test_get_violations_since_filter(self):
        v = MembraneValidator()
        constraint = _make_constraint("c-since", ConstraintType.ACCESS_CONTROL, "deny_all")
        with v._lock:
            v._specs["s-spec"] = _make_spec("s-spec", [constraint])
        before = datetime.now()
        v.validate_operation(_make_op())
        violations = v.get_violations(since=before)
        assert len(violations) == 1


# ── T3j: Custom handlers & triggers ─────────────────────────────────────────

class TestMembraneValidator_Handlers:
    def test_register_custom_constraint_handler(self):
        v = MembraneValidator()
        called = []

        def my_handler(constraint, op):
            called.append(True)
            return ValidationResult(success=True)

        v.register_constraint_handler(ConstraintType.TEMPORAL, my_handler)
        constraint = _make_constraint("c-custom", ConstraintType.TEMPORAL, "custom_rule",
                                       message="Custom")
        with v._lock:
            v._specs["cust-spec"] = _make_spec("cust-spec", [constraint])
        v.validate_operation(_make_op())
        assert called  # custom handler was invoked

    def test_register_trigger_handler_and_execute(self):
        v = MembraneValidator()
        results = []
        v.register_trigger_handler("on_test", lambda ctx: results.append(ctx.get("x")) or 42)
        out = v.execute_trigger("on_test", {"x": 99})
        assert out == 42
        assert results == [99]

    def test_execute_unknown_trigger_returns_none(self):
        v = MembraneValidator()
        result = v.execute_trigger("ghost_trigger", {})
        assert result is None
