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
# Test Phase6 Errors ≡ Test
# 内涵 ≝ {Test, Phase6, Errors}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPhase6Errors)}
# 功能 ⊢ {Test_Phase6, Phase6_Errors, Errors_Init}
# =============================================================================

"""Tests for structured error types (TD-004: agent-readable errors).

Covers:
- ErrorCode enum values
- BOSError dataclass: str, to_dict, to_json, from_exception, from_dict
- BOSError as a real Exception (raise/catch)
- Convenience subclasses: NotFoundError, QuotaExceededBOSError,
  PluginError, FederationError, WorkerError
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
# ErrorCode
# ---------------------------------------------------------------------------


class TestErrorCode:
    def test_all_codes_are_strings(self) -> None:
        """Every ErrorCode value should be a plain str (for JSON serialisation)."""
        for code in ErrorCode:
            assert isinstance(code.value, str), f"{code!r} value is not a str"

    def test_internal_code_value(self) -> None:
        assert ErrorCode.INTERNAL.value == "internal_error"

    def test_not_found_code_value(self) -> None:
        assert ErrorCode.NOT_FOUND.value == "not_found"

    def test_worker_codes_present(self) -> None:
        expected = {"worker_busy", "worker_crashed", "task_cancelled"}
        actual = {c.value for c in ErrorCode}
        assert expected.issubset(actual)

    def test_plugin_codes_present(self) -> None:
        expected = {"plugin_load_failed", "plugin_exec_failed", "plugin_sandbox_error"}
        actual = {c.value for c in ErrorCode}
        assert expected.issubset(actual)

    def test_federation_codes_present(self) -> None:
        expected = {"federation_unreachable", "federation_circuit_open"}
        actual = {c.value for c in ErrorCode}
        assert expected.issubset(actual)


# ---------------------------------------------------------------------------
# BOSError
# ---------------------------------------------------------------------------


class TestBOSError:
    def test_str_contains_code_and_message(self) -> None:
        err = BOSError(ErrorCode.TIMEOUT, "operation timed out", component="scheduler")
        text = str(err)
        assert "timeout" in text
        assert "operation timed out" in text
        assert "scheduler" in text

    def test_str_without_component(self) -> None:
        err = BOSError(ErrorCode.INTERNAL, "boom")
        assert "internal_error" in str(err)
        assert "boom" in str(err)

    def test_to_dict_has_error_true(self) -> None:
        err = BOSError(ErrorCode.INTERNAL, "x")
        assert err.to_dict()["error"] is True

    def test_to_dict_has_all_fields(self) -> None:
        err = BOSError(
            code=ErrorCode.NOT_FOUND,
            message="thing missing",
            component="storage",
            detail={"id": 42},
            cause="original tb",
        )
        d = err.to_dict()
        assert d["code"] == "not_found"
        assert d["message"] == "thing missing"
        assert d["component"] == "storage"
        assert d["detail"] == {"id": 42}
        assert d["cause"] == "original tb"

    def test_to_json_is_valid(self) -> None:
        err = BOSError(ErrorCode.QUOTA_EXCEEDED, "over limit", component="billing")
        parsed = json.loads(err.to_json())
        assert parsed["code"] == "quota_exceeded"
        assert parsed["error"] is True

    def test_from_exception_wraps_correctly(self) -> None:
        try:
            raise ValueError("raw error")
        except ValueError as exc:
            bos = BOSError.from_exception(exc, code=ErrorCode.INTERNAL, component="comp")
        assert bos.code == ErrorCode.INTERNAL
        assert "raw error" in bos.message
        assert bos.component == "comp"
        # traceback should be captured in cause
        assert "ValueError" in bos.cause

    def test_from_dict_roundtrip(self) -> None:
        original = BOSError(
            code=ErrorCode.VALIDATION_FAILED,
            message="bad input",
            component="api",
            detail={"field": "email"},
            cause="traceback here",
        )
        recovered = BOSError.from_dict(original.to_dict())
        assert recovered.code == original.code
        assert recovered.message == original.message
        assert recovered.component == original.component
        assert recovered.detail == original.detail
        assert recovered.cause == original.cause

    def test_is_exception_subclass(self) -> None:
        err = BOSError(ErrorCode.INTERNAL, "test")
        assert isinstance(err, Exception)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(BOSError) as exc_info:
            raise BOSError(ErrorCode.TIMEOUT, "timed out", component="test")
        assert exc_info.value.code == ErrorCode.TIMEOUT

    def test_detail_defaults_to_empty_dict(self) -> None:
        err = BOSError(ErrorCode.INTERNAL, "plain")
        assert err.detail == {}

    def test_cause_defaults_to_empty_string(self) -> None:
        err = BOSError(ErrorCode.INTERNAL, "plain")
        assert err.cause == ""

    def test_to_json_is_deserializable_as_bos_error(self) -> None:
        err = BOSError(ErrorCode.RESOURCE_EXHAUSTED, "oom", component="kernel")
        recovered = BOSError.from_dict(json.loads(err.to_json()))
        assert recovered.code == ErrorCode.RESOURCE_EXHAUSTED


# ---------------------------------------------------------------------------
# Convenience subclasses
# ---------------------------------------------------------------------------


class TestConvenienceErrors:
    def test_not_found_error(self) -> None:
        err = NotFoundError("plugin:my_plugin", component="loader")
        assert err.code == ErrorCode.NOT_FOUND
        assert "plugin:my_plugin" in err.message
        assert err.detail["resource"] == "plugin:my_plugin"

    def test_quota_exceeded_has_tenant_detail(self) -> None:
        err = QuotaExceededBOSError("tenant-1", requested=10.0, available=3.5)
        assert err.code == ErrorCode.QUOTA_EXCEEDED
        assert err.detail["tenant_id"] == "tenant-1"
        assert err.detail["requested"] == 10.0
        assert err.detail["available"] == 3.5

    def test_plugin_error_default_code(self) -> None:
        err = PluginError("my_plugin", "crashed on load")
        assert err.code == ErrorCode.PLUGIN_EXEC_FAILED
        assert err.detail["plugin"] == "my_plugin"
        assert err.component == "plugin_system"

    def test_plugin_error_custom_code(self) -> None:
        err = PluginError("my_plugin", "sandbox violation", code=ErrorCode.PLUGIN_SANDBOX_ERROR)
        assert err.code == ErrorCode.PLUGIN_SANDBOX_ERROR

    def test_federation_error_code(self) -> None:
        err = FederationError("node-42", "unreachable")
        assert err.code == ErrorCode.FEDERATION_UNREACHABLE
        assert err.detail["node_id"] == "node-42"
        assert err.component == "federation"

    def test_federation_error_circuit_open(self) -> None:
        err = FederationError("node-42", "circuit open", code=ErrorCode.FEDERATION_CIRCUIT_OPEN)
        assert err.code == ErrorCode.FEDERATION_CIRCUIT_OPEN

    def test_worker_error_code(self) -> None:
        err = WorkerError("worker-7", "process died")
        assert err.code == ErrorCode.WORKER_CRASHED
        assert err.detail["worker_id"] == "worker-7"
        assert err.component == "worker"

    def test_worker_error_busy_code(self) -> None:
        err = WorkerError("worker-7", "all slots taken", code=ErrorCode.WORKER_BUSY)
        assert err.code == ErrorCode.WORKER_BUSY

    def test_all_subclasses_are_bos_error(self) -> None:
        instances = [
            NotFoundError("x"),
            QuotaExceededBOSError("t", 1.0, 0.0),
            PluginError("p", "msg"),
            FederationError("n", "msg"),
            WorkerError("w", "msg"),
        ]
        for inst in instances:
            assert isinstance(inst, BOSError), f"{type(inst)} is not a BOSError"
            assert isinstance(inst, Exception), f"{type(inst)} is not an Exception"

    def test_convenience_errors_serialise_to_json(self) -> None:
        err = WorkerError("worker-1", "crashed")
        parsed = json.loads(err.to_json())
        assert parsed["error"] is True
        assert parsed["code"] == "worker_crashed"
        assert parsed["detail"]["worker_id"] == "worker-1"

    def test_not_found_can_be_raised(self) -> None:
        with pytest.raises(BOSError) as exc_info:
            raise NotFoundError("config.yaml")
        assert exc_info.value.code == ErrorCode.NOT_FOUND
