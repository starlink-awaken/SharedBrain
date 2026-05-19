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
# Test M11 Structured Errors ≡ Test
# 内涵 ≝ {Test, M11, Structured, Errors}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM11StructuredErrors)}
# 功能 ⊢ {Test_M11, M11_Structured, Structured_Init}
# =============================================================================

"""
# ---
# domain: tests/unit
# layer: test
# status: active
# ---
Unit tests for nucleus/interfaces/structured_errors.py — TD-004.

Covers StructuredError and the four worker-level subclasses.
"""


import json
import math
import time

import pytest

from nucleus.Z_Spore.interfaces.structured_errors import (
    RoleAssignmentError,
    StructuredError,
    WorkerExecutionError,
    WorkerNotFoundError,
    WorkerTimeoutError,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_base(**kwargs) -> StructuredError:
    defaults = dict(code="TEST_CODE", message="test message", domain="test-domain")  # noqa: C408
    defaults.update(kwargs)
    return StructuredError(**defaults)


# ---------------------------------------------------------------------------
# 1. StructuredError.to_dict() — required fields
# ---------------------------------------------------------------------------


class TestStructuredErrorToDict:
    def test_to_dict_has_all_required_fields(self):
        err = _make_base()
        d = err.to_dict()
        assert set(d.keys()) == {"code", "message", "domain", "severity", "context", "timestamp"}

    def test_to_dict_code_matches(self):
        err = _make_base(code="MY_CODE")
        assert err.to_dict()["code"] == "MY_CODE"

    def test_to_dict_message_matches(self):
        err = _make_base(message="something went wrong")
        assert err.to_dict()["message"] == "something went wrong"

    def test_to_dict_domain_matches(self):
        err = _make_base(domain="D-Execution")
        assert err.to_dict()["domain"] == "D-Execution"

    def test_to_dict_default_severity_is_error(self):
        err = _make_base()
        assert err.to_dict()["severity"] == "ERROR"

    def test_to_dict_context_is_dict(self):
        err = _make_base(context={"key": "value"})
        assert err.to_dict()["context"] == {"key": "value"}

    def test_to_dict_timestamp_is_float(self):
        err = _make_base()
        assert isinstance(err.to_dict()["timestamp"], float)
        assert err.to_dict()["timestamp"] > 0


# ---------------------------------------------------------------------------
# 2. StructuredError.to_json() — valid JSON with all fields
# ---------------------------------------------------------------------------


class TestStructuredErrorToJson:
    def test_to_json_is_valid_json(self):
        err = _make_base()
        parsed = json.loads(err.to_json())
        assert isinstance(parsed, dict)

    def test_to_json_contains_all_fields(self):
        err = _make_base()
        parsed = json.loads(err.to_json())
        assert set(parsed.keys()) == {
            "code",
            "message",
            "domain",
            "severity",
            "context",
            "timestamp",
        }

    def test_to_json_round_trip_message(self):
        err = _make_base(message="round-trip check")
        assert json.loads(err.to_json())["message"] == "round-trip check"

    def test_to_json_serializes_context(self):
        err = _make_base(context={"role": "analyst", "count": 3})
        parsed = json.loads(err.to_json())
        assert parsed["context"] == {"role": "analyst", "count": 3}


# ---------------------------------------------------------------------------
# 3. StructuredError.from_exception() — captures exception type
# ---------------------------------------------------------------------------


class TestStructuredErrorFromException:
    def test_from_exception_captures_exception_type(self):
        exc = ValueError("bad value")
        err = StructuredError.from_exception(exc, code="VAL_ERROR", domain="test")
        assert err.context["exception_type"] == "ValueError"

    def test_from_exception_captures_exception_str(self):
        exc = RuntimeError("runtime failure")
        err = StructuredError.from_exception(exc, code="RT_ERR", domain="test")
        assert err.context["exception_str"] == "runtime failure"

    def test_from_exception_uses_exc_message(self):
        exc = KeyError("missing_key")
        err = StructuredError.from_exception(exc, code="KEY_ERR", domain="test")
        assert "missing_key" in err.message

    def test_from_exception_merges_extra_context(self):
        exc = OSError("disk full")
        err = StructuredError.from_exception(
            exc, code="IO_ERR", domain="test", context={"path": "/var/data"}
        )
        assert err.context["path"] == "/var/data"
        # In Python 3, IOError is an alias for OSError
        assert err.context["exception_type"] in ("IOError", "OSError")

    def test_from_exception_default_severity_error(self):
        exc = Exception("oops")
        err = StructuredError.from_exception(exc, code="X", domain="test")
        assert err.severity == "ERROR"

    def test_from_exception_custom_severity(self):
        exc = Exception("warning")
        err = StructuredError.from_exception(exc, code="X", domain="test", severity="WARN")
        assert err.severity == "WARN"


# ---------------------------------------------------------------------------
# 4. Subclass default codes and severities
# ---------------------------------------------------------------------------


class TestSubclassDefaults:
    def test_worker_not_found_default_code(self):
        err = WorkerNotFoundError(domain="D-Execution")
        assert err.code == "WORKER_NOT_FOUND"

    def test_worker_not_found_default_severity(self):
        err = WorkerNotFoundError(domain="D-Execution")
        assert err.severity == "ERROR"

    def test_worker_timeout_default_code(self):
        err = WorkerTimeoutError(domain="D-Execution")
        assert err.code == "WORKER_TIMEOUT"

    def test_worker_timeout_default_severity(self):
        err = WorkerTimeoutError(domain="D-Execution")
        assert err.severity == "WARN"

    def test_worker_execution_default_code(self):
        err = WorkerExecutionError(domain="D-Execution")
        assert err.code == "WORKER_EXEC_FAILED"

    def test_worker_execution_default_severity(self):
        err = WorkerExecutionError(domain="D-Execution")
        assert err.severity == "ERROR"

    def test_role_assignment_default_code(self):
        err = RoleAssignmentError(domain="D-Execution")
        assert err.code == "ROLE_ASSIGN_FAILED"

    def test_role_assignment_default_severity(self):
        err = RoleAssignmentError(domain="D-Execution")
        assert err.severity == "ERROR"


# ---------------------------------------------------------------------------
# 5. Severity validation
# ---------------------------------------------------------------------------


class TestSeverityValidation:
    @pytest.mark.parametrize("sev", ["INFO", "WARN", "ERROR", "FATAL"])
    def test_valid_severities_accepted(self, sev):
        err = _make_base(severity=sev)
        assert err.severity == sev

    def test_invalid_severity_raises_value_error(self):
        with pytest.raises(ValueError, match="severity"):
            _make_base(severity="CRITICAL")

    def test_lowercase_severity_rejected(self):
        with pytest.raises(ValueError):
            _make_base(severity="error")


# ---------------------------------------------------------------------------
# 6. Serialisation round-trip
# ---------------------------------------------------------------------------


class TestRoundTrip:
    def test_to_dict_and_back_via_constructor(self):
        original = StructuredError(
            code="ROUND_TRIP",
            message="check me",
            domain="test",
            severity="FATAL",
            context={"x": 1},
            timestamp=1_000_000.0,
        )
        d = original.to_dict()
        restored = StructuredError(**d)
        assert restored.code == original.code
        assert restored.message == original.message
        assert restored.domain == original.domain
        assert restored.severity == original.severity
        assert restored.context == original.context
        assert math.isclose(restored.timestamp, original.timestamp)

    def test_json_round_trip(self):
        original = _make_base(code="JSON_RT", message="json check", severity="INFO")
        parsed = json.loads(original.to_json())
        restored = StructuredError(**parsed)
        assert restored.code == "JSON_RT"
        assert restored.severity == "INFO"

    def test_timestamp_default_is_recent(self):
        before = time.time()
        err = _make_base()
        after = time.time()
        assert before <= err.timestamp <= after

    def test_subclass_is_exception(self):
        err = WorkerExecutionError(message="boom", domain="D-Execution")
        assert isinstance(err, Exception)
        assert isinstance(err, StructuredError)
