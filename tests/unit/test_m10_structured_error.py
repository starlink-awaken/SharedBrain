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
# Test M10 Structured Error ≡ Test
# 内涵 ≝ {Test, M10, Structured, Error}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10StructuredError)}
# 功能 ⊢ {Test_M10, M10_Structured, Structured_Init}
# =============================================================================

"""
---
Type: Test
Layer: Unit
Domain: nucleus/interfaces
Status: ACTIVE
Updated: 2026-03-08
Keywords: [error, structured, catalog, bos-error, unit-test, TD-004]
---
Unit tests for nucleus/interfaces/structured_error.py — BosError + ErrorCatalog.

Coverage matrix:
- BosError creation and to_dict() serialisation
- ErrorCatalog factory methods produce correct codes / domains
- BosError is a proper Exception (can be raised and caught)
- String representation always includes code
- JSON output is valid and contains all required fields
- ErrorDomain / ErrorSeverity enum values are stable
"""


import json

import pytest

from nucleus.Z_Spore.interfaces.structured_error import (
    BosError,
    ErrorCatalog,
    ErrorDomain,
    ErrorSeverity,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_REQUIRED_DICT_KEYS = frozenset(
    {"code", "domain", "severity", "message", "context", "trace_id", "suggestion", "timestamp"}
)


def _valid_dict(d: dict) -> bool:
    """Return True if all required keys are present in the dict."""
    return _REQUIRED_DICT_KEYS.issubset(d.keys())


# ===========================================================================
# BosError — construction and basic properties
# ===========================================================================


class TestBosErrorConstruction:
    def test_fields_accessible(self) -> None:
        err = BosError(
            code="E9001",
            domain=ErrorDomain.GOVERNANCE,
            severity=ErrorSeverity.WARNING,
            message="quorum not reached",
            context={"votes": 2, "required": 3},
        )
        assert err.code == "E9001"
        assert err.domain is ErrorDomain.GOVERNANCE
        assert err.severity is ErrorSeverity.WARNING
        assert err.message == "quorum not reached"
        assert err.context["votes"] == 2

    def test_defaults_are_applied(self) -> None:
        err = BosError(
            code="E0001",
            domain=ErrorDomain.KERNEL,
            severity=ErrorSeverity.ERROR,
            message="route failed",
            context={},
        )
        assert err.trace_id == ""
        assert err.suggestion == ""
        assert err.timestamp  # non-empty string

    def test_timestamp_iso8601_format(self) -> None:
        err = BosError(
            code="E1001",
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message="timed out",
            context={},
        )
        # Basic check: YYYY-MM-DDThh:mm:ssZ
        ts = err.timestamp
        assert "T" in ts
        assert ts.endswith("Z")
        assert len(ts) == 20  # exact ISO-8601 UTC format


# ===========================================================================
# BosError — exception protocol
# ===========================================================================


class TestBosErrorAsException:
    def test_is_exception_subclass(self) -> None:
        err = BosError(
            code="E4001",
            domain=ErrorDomain.IMMUNITY,
            severity=ErrorSeverity.ERROR,
            message="denied",
            context={},
        )
        assert isinstance(err, Exception)

    def test_can_be_raised_and_caught(self) -> None:
        with pytest.raises(BosError) as exc_info:
            raise BosError(
                code="E1004",
                domain=ErrorDomain.EXECUTION,
                severity=ErrorSeverity.ERROR,
                message="execution failed",
                context={"task_id": "t-99"},
            )
        assert exc_info.value.code == "E1004"

    def test_can_be_caught_as_base_exception(self) -> None:
        caught: Exception | None = None
        try:
            raise BosError(
                code="E2001",
                domain=ErrorDomain.MEMORY,
                severity=ErrorSeverity.ERROR,
                message="memory miss",
                context={},
            )
        except Exception as exc:  # noqa: BLE001
            caught = exc
        assert caught is not None
        assert isinstance(caught, BosError)

    def test_str_includes_code(self) -> None:
        err = BosError(
            code="E3001",
            domain=ErrorDomain.GATEWAY,
            severity=ErrorSeverity.CRITICAL,
            message="gateway unreachable",
            context={},
        )
        s = str(err)
        assert "E3001" in s
        assert "gateway unreachable" in s

    def test_str_format_is_bracket_code_space_message(self) -> None:
        err = BosError(
            code="E5001",
            domain=ErrorDomain.ECONOMY,
            severity=ErrorSeverity.ERROR,
            message="insufficient EU",
            context={},
        )
        assert str(err) == "[E5001] insufficient EU"


# ===========================================================================
# BosError — to_dict() serialisation
# ===========================================================================


class TestBosErrorToDict:
    def test_to_dict_contains_all_required_keys(self) -> None:
        err = BosError(
            code="E1001",
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message="timed out",
            context={"task_id": "task-1", "timeout_s": 30.0},
            trace_id="trace-abc",
            suggestion="try again",
        )
        d = err.to_dict()
        assert _valid_dict(d), f"Missing keys: {_REQUIRED_DICT_KEYS - d.keys()}"

    def test_to_dict_enum_values_are_strings(self) -> None:
        err = BosError(
            code="E4001",
            domain=ErrorDomain.IMMUNITY,
            severity=ErrorSeverity.ERROR,
            message="denied",
            context={},
        )
        d = err.to_dict()
        # Enum objects must NOT appear in the dict — json.dumps must succeed
        assert isinstance(d["domain"], str)
        assert isinstance(d["severity"], str)

    def test_to_dict_is_json_serialisable(self) -> None:
        err = BosError(
            code="E0001",
            domain=ErrorDomain.KERNEL,
            severity=ErrorSeverity.ERROR,
            message="route failed",
            context={"uri": "bos://exec/task/run"},
        )
        raw = json.dumps(err.to_dict())
        parsed = json.loads(raw)
        assert parsed["code"] == "E0001"
        assert parsed["domain"] == "0"  # ErrorDomain.KERNEL.value

    def test_to_dict_context_is_preserved(self) -> None:
        ctx = {"worker_id": "w-42", "retries": 3}
        err = BosError(
            code="E1002",
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message="worker not found",
            context=ctx,
        )
        d = err.to_dict()
        assert d["context"]["worker_id"] == "w-42"
        assert d["context"]["retries"] == 3

    def test_to_dict_suggestion_and_trace_id(self) -> None:
        err = BosError(
            code="E1003",
            domain=ErrorDomain.EXECUTION,
            severity=ErrorSeverity.ERROR,
            message="queue full",
            context={},
            trace_id="span-xyz",
            suggestion="drain the queue",
        )
        d = err.to_dict()
        assert d["trace_id"] == "span-xyz"
        assert d["suggestion"] == "drain the queue"


# ===========================================================================
# ErrorCatalog — factory methods
# ===========================================================================


class TestErrorCatalogFactories:
    def test_task_timeout_code_and_domain(self) -> None:
        err = ErrorCatalog.task_timeout("task-1", timeout_s=15.0)
        assert err.code == ErrorCatalog.E1001_TASK_TIMEOUT
        assert err.domain is ErrorDomain.EXECUTION
        assert err.severity is ErrorSeverity.ERROR
        assert "task-1" in err.message
        assert "15.0" in err.message
        assert err.context["task_id"] == "task-1"
        assert err.context["timeout_s"] == 15.0

    def test_task_timeout_trace_id_propagated(self) -> None:
        err = ErrorCatalog.task_timeout("t-99", timeout_s=5.0, trace_id="tr-001")
        assert err.trace_id == "tr-001"

    def test_worker_not_found_code_and_domain(self) -> None:
        err = ErrorCatalog.worker_not_found("role-x", reason="no slots")
        assert err.code == ErrorCatalog.E1002_WORKER_NOT_FOUND
        assert err.domain is ErrorDomain.EXECUTION
        assert "role-x" in err.message
        assert err.context["worker_id"] == "role-x"
        assert err.context["reason"] == "no slots"

    def test_task_queue_full_code_and_domain(self) -> None:
        err = ErrorCatalog.task_queue_full(limit=100)
        assert err.code == ErrorCatalog.E1003_TASK_QUEUE_FULL
        assert err.domain is ErrorDomain.EXECUTION
        assert err.context["limit"] == 100

    def test_execution_failed_code_and_domain(self) -> None:
        err = ErrorCatalog.execution_failed("task-42", reason="oom")
        assert err.code == ErrorCatalog.E1004_EXECUTION_FAILED
        assert err.domain is ErrorDomain.EXECUTION
        assert "task-42" in err.message
        assert err.context["reason"] == "oom"

    def test_permission_denied_code_and_domain(self) -> None:
        err = ErrorCatalog.permission_denied("agent-bob", "write", "storage/x")
        assert err.code == ErrorCatalog.E4001_PERMISSION_DENIED
        assert err.domain is ErrorDomain.IMMUNITY
        assert "agent-bob" in err.message
        assert err.context["actor"] == "agent-bob"
        assert err.context["action"] == "write"
        assert err.context["resource"] == "storage/x"

    def test_uri_route_failed_code_and_domain(self) -> None:
        err = ErrorCatalog.uri_route_failed("bos://exec/task/run", reason="domain offline")
        assert err.code == ErrorCatalog.E0001_URI_ROUTE_FAILED
        assert err.domain is ErrorDomain.KERNEL
        assert "bos://exec/task/run" in err.message
        assert err.context["uri"] == "bos://exec/task/run"

    def test_all_factory_errors_have_suggestion(self) -> None:
        """Every factory method should produce a non-empty remediation hint."""
        errors = [
            ErrorCatalog.task_timeout("t", 1.0),
            ErrorCatalog.worker_not_found("w"),
            ErrorCatalog.task_queue_full(50),
            ErrorCatalog.execution_failed("t", "bad"),
            ErrorCatalog.permission_denied("a", "read", "r"),
            ErrorCatalog.uri_route_failed("bos://x", "down"),
        ]
        for err in errors:
            assert err.suggestion, f"{err.code} has no suggestion"

    def test_all_factory_errors_are_bos_error_instances(self) -> None:
        errors = [
            ErrorCatalog.task_timeout("t", 1.0),
            ErrorCatalog.worker_not_found("w"),
            ErrorCatalog.task_queue_full(50),
            ErrorCatalog.execution_failed("t", "bad"),
            ErrorCatalog.permission_denied("a", "read", "r"),
            ErrorCatalog.uri_route_failed("bos://x", "down"),
        ]
        for err in errors:
            assert isinstance(err, BosError)
            assert isinstance(err, Exception)

    def test_factory_errors_are_json_serialisable(self) -> None:
        err = ErrorCatalog.task_timeout("task-x", timeout_s=60.0, trace_id="tr-42")
        raw = json.dumps(err.to_dict())
        parsed = json.loads(raw)
        assert parsed["code"] == "E1001"
        assert parsed["trace_id"] == "tr-42"
        assert parsed["context"]["timeout_s"] == 60.0


# ===========================================================================
# ErrorDomain / ErrorSeverity — enum stability
# ===========================================================================


class TestEnumValues:
    def test_error_domain_values(self) -> None:
        assert ErrorDomain.KERNEL.value == "0"
        assert ErrorDomain.EXECUTION.value == "1"
        assert ErrorDomain.MEMORY.value == "2"
        assert ErrorDomain.GATEWAY.value == "3"
        assert ErrorDomain.IMMUNITY.value == "4"
        assert ErrorDomain.ECONOMY.value == "5"
        assert ErrorDomain.GENESIS.value == "6"
        assert ErrorDomain.EXCRETION.value == "7"
        assert ErrorDomain.MONITORING.value == "8"
        assert ErrorDomain.GOVERNANCE.value == "9"

    def test_error_severity_values(self) -> None:
        assert ErrorSeverity.WARNING.value == "WARNING"
        assert ErrorSeverity.ERROR.value == "ERROR"
        assert ErrorSeverity.CRITICAL.value == "CRITICAL"

    def test_error_catalog_code_constants(self) -> None:
        """Code strings must match their doc comment prefix."""
        assert ErrorCatalog.E0001_URI_ROUTE_FAILED == "E0001"
        assert ErrorCatalog.E1001_TASK_TIMEOUT == "E1001"
        assert ErrorCatalog.E1002_WORKER_NOT_FOUND == "E1002"
        assert ErrorCatalog.E1003_TASK_QUEUE_FULL == "E1003"
        assert ErrorCatalog.E1004_EXECUTION_FAILED == "E1004"
        assert ErrorCatalog.E4001_PERMISSION_DENIED == "E4001"


# ===========================================================================
# Integration — re-exported from the canonical interfaces package
# ===========================================================================


class TestPackageExports:
    def test_error_catalog_importable_from_package(self) -> None:
        from nucleus.Z_Spore.interfaces import ErrorCatalog as EC

        assert EC is ErrorCatalog

    def test_error_domain_importable_from_package(self) -> None:
        from nucleus.Z_Spore.interfaces import ErrorDomain as ED

        assert ED is ErrorDomain

    def test_error_severity_importable_from_package(self) -> None:
        from nucleus.Z_Spore.interfaces import ErrorSeverity as ES

        assert ES is ErrorSeverity
