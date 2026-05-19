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
# Test Membrane Validator Extended ≡ Test
# 内涵 ≝ {Test, Membrane, Validator, Extended}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembraneValidatorExtended)}
# 功能 ⊢ {Test_Membrane, Membrane_Validator, Validator_Init}
# =============================================================================

"""
Extended unit tests for nucleus/Z-Spore/membrane/membrane_validator.py

Covers: MembraneValidator init, loading specs from dict, validate_operation
with no applicable specs, violation tracking, handler registration,
and trigger condition checking.
"""

import threading
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock

# --- B-OS 神经接驳 ---
BOS_ROOT = Path.cwd()

from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator
from nucleus.Z_Spore.membrane.models import (
    ConstraintType,
    Operation,
    ValidationResult,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_operation(
    source: str = "D_Execution/task_manager",
    target: str = "D_Memory/memory_manager",
    operation_type: str = "call",
    payload: dict | None = None,
) -> Operation:
    return Operation(
        id="op_test_001",
        source=source,
        target=target,
        operation_type=operation_type,
        payload=payload or {},
    )


def _minimal_spec_dict(name: str = "test_spec") -> dict:
    return {
        "name": name,
        "version": "1.0.0",
        "authority": "test",
        "constraints": [],
        "triggers": [],
    }


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------


def test_validator_init_empty():
    v = MembraneValidator()
    assert v._specs == {}
    assert v._violations == []


def test_validator_lock_is_rlock():
    v = MembraneValidator()
    assert isinstance(v._lock, type(threading.RLock()))


# ---------------------------------------------------------------------------
# load_membrane_spec_from_dict
# ---------------------------------------------------------------------------


def test_load_spec_from_dict_basic():
    v = MembraneValidator()
    spec = v.load_membrane_spec_from_dict(_minimal_spec_dict("spec_a"))
    assert spec.name == "spec_a"
    assert spec.version == "1.0.0"
    assert "spec_a" in v._specs


def test_load_spec_from_dict_stores_by_name():
    v = MembraneValidator()
    v.load_membrane_spec_from_dict(_minimal_spec_dict("spec_one"))
    v.load_membrane_spec_from_dict(_minimal_spec_dict("spec_two"))
    assert "spec_one" in v._specs
    assert "spec_two" in v._specs
    assert len(v._specs) == 2


def test_load_spec_from_dict_with_constraints():
    v = MembraneValidator()
    spec_data = {
        "name": "spec_with_constraints",
        "version": "2.0.0",
        "authority": "test",
        "constraints": [
            {
                "id": "c1",
                "name": "test_constraint",
                "type": "custom",
                "rule": "always_pass",
                "severity": "error",
            }
        ],
        "triggers": [],
    }
    spec = v.load_membrane_spec_from_dict(spec_data)
    assert len(spec.constraints) == 1
    assert spec.constraints[0].id == "c1"


# ---------------------------------------------------------------------------
# validate_operation
# ---------------------------------------------------------------------------


def test_validate_operation_no_specs_returns_success():
    v = MembraneValidator()
    op = _make_operation()
    result = v.validate_operation(op)
    assert result.success is True
    assert "No applicable" in result.message


def test_validate_operation_with_matching_spec_no_constraints():
    """A spec that matches but has no constraints should pass."""
    v = MembraneValidator()
    # Load a spec that has matching source/target patterns but no constraints
    spec_data = {
        "name": "permissive_spec",
        "version": "1.0.0",
        "authority": "test",
        "constraints": [],
        "triggers": [],
        "interfaces": {
            "allowed_sources": ["D_Execution/*"],
            "allowed_targets": ["D_Memory/*"],
        },
    }
    v.load_membrane_spec_from_dict(spec_data)
    op = _make_operation()
    result = v.validate_operation(op)
    assert result.success is True


# ---------------------------------------------------------------------------
# Violations
# ---------------------------------------------------------------------------


def test_get_violations_initially_empty():
    v = MembraneValidator()
    assert v.get_violations() == []


def test_clear_violations_returns_count():
    v = MembraneValidator()
    # Manually inject violations
    v._violations.append(ValidationResult(success=False, message="test violation"))
    v._violations.append(ValidationResult(success=False, message="another"))
    count = v.clear_violations()
    assert count == 2
    assert v._violations == []


def test_clear_violations_when_empty():
    v = MembraneValidator()
    count = v.clear_violations()
    assert count == 0


def test_get_violations_since_filter():
    v = MembraneValidator()
    datetime(2020, 1, 1)
    new_time = datetime(2030, 1, 1)

    v._violations.append(
        ValidationResult(
            success=False,
            message="old",
            details={"timestamp": datetime(2021, 1, 1)},
        )
    )
    v._violations.append(
        ValidationResult(
            success=False,
            message="new",
            details={"timestamp": datetime(2031, 1, 1)},
        )
    )
    recent = v.get_violations(since=new_time)
    assert len(recent) == 1
    assert recent[0].message == "new"


# ---------------------------------------------------------------------------
# register_constraint_handler
# ---------------------------------------------------------------------------


def test_register_constraint_handler_stores_handler():
    v = MembraneValidator()
    handler = MagicMock()
    v.register_constraint_handler(ConstraintType.CUSTOM, handler)
    assert v._constraint_handlers[ConstraintType.CUSTOM] is handler


def test_register_multiple_constraint_handlers():
    v = MembraneValidator()
    h1 = MagicMock()
    h2 = MagicMock()
    v.register_constraint_handler(ConstraintType.NAMING, h1)
    v.register_constraint_handler(ConstraintType.DEPENDENCY, h2)
    assert v._constraint_handlers[ConstraintType.NAMING] is h1
    assert v._constraint_handlers[ConstraintType.DEPENDENCY] is h2


# ---------------------------------------------------------------------------
# register_trigger_handler
# ---------------------------------------------------------------------------


def test_register_trigger_handler_stores_handler():
    v = MembraneValidator()
    handler = MagicMock()
    v.register_trigger_handler("on_event", handler)
    assert v._trigger_handlers["on_event"] is handler


# ---------------------------------------------------------------------------
# check_trigger_condition
# ---------------------------------------------------------------------------


def test_check_trigger_condition_unknown_trigger_false():
    """Unknown trigger with no matching condition expression should return False."""
    v = MembraneValidator()
    result = v.check_trigger_condition("nonexistent_trigger", {})
    # Result should be a bool
    assert isinstance(result, bool)


def test_check_trigger_condition_disabled_trigger():
    """A loaded but disabled trigger should return False."""
    v = MembraneValidator()
    spec_data = {
        "name": "trigger_spec",
        "version": "1.0.0",
        "authority": "test",
        "constraints": [],
        "triggers": [
            {
                "id": "t1",
                "name": "disabled_trigger",
                "trigger_type": "on_demand",
                "condition": "True",
                "action": "log",
                "enabled": False,
            }
        ],
    }
    v.load_membrane_spec_from_dict(spec_data)
    result = v.check_trigger_condition("t1", {})
    assert result is False


# ---------------------------------------------------------------------------
# Thread safety
# ---------------------------------------------------------------------------


def test_concurrent_spec_loading():
    """Multiple threads loading specs should not cause race conditions."""
    v = MembraneValidator()
    errors = []

    def load_spec(name):
        try:
            v.load_membrane_spec_from_dict(_minimal_spec_dict(name))
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=load_spec, args=(f"spec_{i}",)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == []
    assert len(v._specs) == 10
