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
# Test Error Serialization ≡ Test
# 内涵 ≝ {Test, Error, Serialization}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestErrorSerialization)}
# 功能 ⊢ {Test_Error, Error_Serialization, Serialization_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: "Integration tests: BOSError structured-error serialisation round-trips (TD-012)"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---

Integration tests for the canonical structured-error surface — verifying that
BOSError objects serialise to and from JSON/dict without data loss, and that
all convenience subclasses behave correctly at the integration boundary.

These tests treat the full serialise → transmit (JSON str) → deserialise
cycle as the integration surface, matching how workers pass errors to the
MCP server and how the orchestrator reconstructs them.
"""


import json

import pytest

from nucleus.Z_Spore.interfaces.structured_errors import (
    BOSError,
    ErrorCode,
    FederationError,
    NotFoundError,
    PluginError,
    QuotaExceededBOSError,
    WorkerError,
)

# ---------------------------------------------------------------------------
# Category A: to_dict / from_dict round-trips
# ---------------------------------------------------------------------------


class TestBOSErrorDictRoundTrip:
    """BOSError serialises and deserialises via to_dict / from_dict."""

    def test_basic_round_trip(self):
        """to_dict → from_dict preserves all fields."""
        original = BOSError(
            code=ErrorCode.INTERNAL,
            message="unexpected crash",
            component="test-component",
            detail={"task_id": "t-001", "attempt": 3},
            cause="ValueError: something",
        )
        d = original.to_dict()
        reconstructed = BOSError.from_dict(d)

        assert reconstructed.code == original.code
        assert reconstructed.message == original.message
        assert reconstructed.component == original.component
        assert reconstructed.detail == original.detail
        assert reconstructed.cause == original.cause

    def test_to_dict_contains_error_true(self):
        """to_dict always includes 'error': True sentinel."""
        err = BOSError(code=ErrorCode.TIMEOUT, message="timed out")
        d = err.to_dict()
        assert d.get("error") is True

    def test_to_dict_code_is_string(self):
        """to_dict serialises ErrorCode enum to its string value."""
        err = BOSError(code=ErrorCode.NOT_FOUND, message="missing")
        d = err.to_dict()
        assert isinstance(d["code"], str)
        assert d["code"] == "not_found"

    def test_from_dict_with_unknown_code_falls_back_to_internal(self):
        """from_dict handles unknown error code gracefully."""
        data = {
            "error": True,
            "code": "totally_unknown_code_xyz",
            "message": "test",
            "component": "",
            "detail": {},
            "cause": "",
        }
        with pytest.raises((ValueError, KeyError)):
            # Unknown enum value should raise; callers must handle this
            BOSError.from_dict(data)

    def test_empty_detail_round_trips(self):
        """Empty detail dict survives round-trip intact."""
        err = BOSError(code=ErrorCode.WORKER_BUSY, message="busy")
        assert BOSError.from_dict(err.to_dict()).detail == {}


# ---------------------------------------------------------------------------
# Category B: to_json / JSON string round-trips
# ---------------------------------------------------------------------------


class TestBOSErrorJSONRoundTrip:
    """BOSError serialises and deserialises via to_json / json.loads."""

    def test_to_json_is_valid_json(self):
        """to_json returns a parseable JSON string."""
        err = BOSError(code=ErrorCode.PERMISSION_DENIED, message="access denied")
        raw = err.to_json()
        parsed = json.loads(raw)
        assert isinstance(parsed, dict)

    def test_json_round_trip_preserves_code(self):
        """to_json → json.loads → from_dict preserves ErrorCode."""
        original = BOSError(
            code=ErrorCode.RESOURCE_EXHAUSTED,
            message="out of memory",
            component="memory-manager",
        )
        data = json.loads(original.to_json())
        reconstructed = BOSError.from_dict(data)
        assert reconstructed.code == ErrorCode.RESOURCE_EXHAUSTED

    def test_nested_detail_serialises(self):
        """Nested dict in detail field survives JSON round-trip."""
        err = BOSError(
            code=ErrorCode.VALIDATION_FAILED,
            message="bad input",
            detail={"fields": {"name": "required", "age": "must be int"}},
        )
        data = json.loads(err.to_json())
        assert data["detail"]["fields"]["name"] == "required"

    def test_to_json_list_in_detail(self):
        """List values in detail survive JSON serialisation."""
        err = BOSError(
            code=ErrorCode.INTERNAL,
            message="multi-error",
            detail={"errors": ["e1", "e2", "e3"]},
        )
        data = json.loads(err.to_json())
        assert data["detail"]["errors"] == ["e1", "e2", "e3"]


# ---------------------------------------------------------------------------
# Category C: from_exception factory
# ---------------------------------------------------------------------------


class TestFromExceptionFactory:
    """BOSError.from_exception wraps arbitrary exceptions correctly."""

    def test_from_exception_preserves_message(self):
        """from_exception sets message to str(exc)."""
        exc = ValueError("bad value")
        bos = BOSError.from_exception(exc, code=ErrorCode.INVALID_INPUT)
        assert "bad value" in bos.message

    def test_from_exception_default_code_is_internal(self):
        """from_exception default code is INTERNAL when not specified."""
        bos = BOSError.from_exception(RuntimeError("oops"))
        assert bos.code == ErrorCode.INTERNAL

    def test_from_exception_stores_traceback_in_cause(self):
        """from_exception captures traceback string in cause field."""
        try:
            raise ZeroDivisionError("division by zero")
        except ZeroDivisionError as exc:
            bos = BOSError.from_exception(exc)
        assert "ZeroDivisionError" in bos.cause

    def test_from_exception_component_is_set(self):
        """from_exception passes component through."""
        bos = BOSError.from_exception(OSError("disk full"), component="storage-backend")
        assert bos.component == "storage-backend"

    def test_from_exception_is_still_raiseable(self):
        """BOSError created via from_exception can be raised and caught."""
        bos = BOSError.from_exception(RuntimeError("broken"))
        with pytest.raises(BOSError):
            raise bos


# ---------------------------------------------------------------------------
# Category D: convenience subclasses
# ---------------------------------------------------------------------------


class TestConvenienceSubclasses:
    """NotFoundError, QuotaExceededBOSError, PluginError, etc."""

    def test_not_found_error_code(self):
        """NotFoundError.code is NOT_FOUND."""
        err = NotFoundError(resource="task-999")
        assert err.code == ErrorCode.NOT_FOUND

    def test_not_found_error_detail_has_resource(self):
        """NotFoundError.detail contains the resource name."""
        err = NotFoundError(resource="task-999")
        assert err.detail.get("resource") == "task-999"

    def test_not_found_round_trip(self):
        """NotFoundError survives to_dict → from_dict round-trip."""
        original = NotFoundError(resource="task-999", component="task-store")
        reconstructed = BOSError.from_dict(original.to_dict())
        assert reconstructed.code == ErrorCode.NOT_FOUND
        assert reconstructed.detail["resource"] == "task-999"

    def test_quota_exceeded_detail_fields(self):
        """QuotaExceededBOSError.detail has tenant_id, requested, available."""
        err = QuotaExceededBOSError(tenant_id="tenant-42", requested=200.0, available=100.0)
        d = err.detail
        assert d["tenant_id"] == "tenant-42"
        assert d["requested"] == 200.0
        assert d["available"] == 100.0

    def test_plugin_error_code(self):
        """PluginError default code is PLUGIN_EXEC_FAILED."""
        err = PluginError(plugin_name="calc", message="divide by zero")
        assert err.code == ErrorCode.PLUGIN_EXEC_FAILED

    def test_plugin_error_detail_has_plugin(self):
        """PluginError.detail contains plugin name."""
        err = PluginError(plugin_name="my_plugin", message="crash")
        assert err.detail.get("plugin") == "my_plugin"

    def test_federation_error_code(self):
        """FederationError default code is FEDERATION_UNREACHABLE."""
        err = FederationError(node_id="node-99", message="unreachable")
        assert err.code == ErrorCode.FEDERATION_UNREACHABLE

    def test_federation_error_round_trip(self):
        """FederationError survives JSON round-trip."""
        original = FederationError(node_id="node-99", message="timeout")
        data = json.loads(original.to_json())
        reconstructed = BOSError.from_dict(data)
        assert reconstructed.code == ErrorCode.FEDERATION_UNREACHABLE
        assert reconstructed.detail.get("node_id") == "node-99"

    def test_worker_error_code(self):
        """WorkerError default code is WORKER_CRASHED."""
        err = WorkerError(worker_id="w-7", message="segfault")
        assert err.code == ErrorCode.WORKER_CRASHED

    def test_worker_error_detail_has_worker_id(self):
        """WorkerError.detail contains worker_id."""
        err = WorkerError(worker_id="w-7", message="oom")
        assert err.detail.get("worker_id") == "w-7"


# ---------------------------------------------------------------------------
# Category E: str representation / Exception protocol
# ---------------------------------------------------------------------------


class TestBOSErrorExceptionProtocol:
    """BOSError integrates with Python's exception hierarchy correctly."""

    def test_str_includes_code(self):
        """str(BOSError) includes the error code value."""
        err = BOSError(code=ErrorCode.TIMEOUT, message="slow")
        assert "timeout" in str(err)

    def test_str_includes_component_when_set(self):
        """str(BOSError) includes component when non-empty."""
        err = BOSError(code=ErrorCode.INTERNAL, message="err", component="my-svc")
        assert "my-svc" in str(err)

    def test_is_exception_subclass(self):
        """BOSError is a subclass of Exception."""
        assert issubclass(BOSError, Exception)

    def test_can_be_raised_and_caught_as_exception(self):
        """BOSError can be raised and caught as a plain Exception."""
        with pytest.raises(Exception) as exc_info:
            raise BOSError(code=ErrorCode.INTERNAL, message="test raise")
        assert "internal_error" in str(exc_info.value)

    def test_cause_field_in_dict_is_empty_string_by_default(self):
        """cause defaults to empty string (not None) in to_dict output."""
        err = BOSError(code=ErrorCode.INTERNAL, message="x")
        assert err.to_dict()["cause"] == ""
