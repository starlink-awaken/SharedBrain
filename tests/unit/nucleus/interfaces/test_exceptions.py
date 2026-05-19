from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Layer: Z-Microkernel
Summary: Unit tests for nucleus/interfaces/exceptions.py — BosError.__repr__ with/without context.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Exceptions ≡ Test
# 内涵 ≝ {Test, Exceptions}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExceptions)}
# 功能 ⊢ {Test_Exceptions, Init_Test, Validate_Exceptions}
# =============================================================================
from nucleus.Z_Spore.interfaces.exceptions import (
    BosError,
    EntityNotFoundError,
    TransactionFailedError,
)

# ---------------------------------------------------------------------------
# BosError.__repr__
# ---------------------------------------------------------------------------


class TestBosErrorRepr:
    """__repr__ includes context dict only when it is non-empty."""

    def test_repr_no_context(self):
        err = BosError("disk full", code="E500")
        r = repr(err)
        assert "BosError" in r
        assert "disk full" in r
        assert "E500" in r
        assert "context" not in r

    def test_repr_empty_context_explicit(self):
        err = BosError("something failed", code="E001", context={})
        r = repr(err)
        assert "context" not in r

    def test_repr_with_non_empty_context(self):
        err = BosError("disk full", code="E500", context={"path": "/tmp"})
        r = repr(err)
        assert "context" in r
        assert "/tmp" in r

    def test_repr_context_multi_keys(self):
        err = BosError("oops", code="ERR", context={"a": 1, "b": 2})
        r = repr(err)
        assert "context" in r
        assert "'a'" in r or "a" in r

    def test_repr_format_no_code(self):
        err = BosError("something")
        r = repr(err)
        assert "BosError" in r
        assert "None" in r  # code=None shown


# ---------------------------------------------------------------------------
# BosError context isolation
# ---------------------------------------------------------------------------


class TestBosErrorContextIsolation:
    """Context dict is shallow-copied so external mutation doesn't affect error."""

    def test_context_is_copy(self):
        ctx = {"key": "val"}
        err = BosError("msg", context=ctx)
        ctx["key"] = "mutated"
        assert err.context["key"] == "val"

    def test_no_context_defaults_to_empty_dict(self):
        err = BosError("msg")
        assert err.context == {}

    def test_equality_ignores_context(self):
        e1 = BosError("msg", code="X", context={"a": 1})
        e2 = BosError("msg", code="X", context={"b": 2})
        assert e1 == e2


# ---------------------------------------------------------------------------
# EntityNotFoundError
# ---------------------------------------------------------------------------


class TestEntityNotFoundError:
    """EntityNotFoundError sets entity_type and entity_id on the exception."""

    def test_default_code(self):
        err = EntityNotFoundError("User", "u123")
        assert err.code == "NOT_FOUND"

    def test_message_contains_entity_id(self):
        err = EntityNotFoundError("User", "u123")
        assert "u123" in str(err)

    def test_message_no_entity_id(self):
        err = EntityNotFoundError("User")
        assert "User not found" in str(err)

    def test_repr_subclass_name(self):
        err = EntityNotFoundError("Order", "o99")
        assert "EntityNotFoundError" in repr(err)


# ---------------------------------------------------------------------------
# TransactionFailedError
# ---------------------------------------------------------------------------


class TestTransactionFailedError:
    """TransactionFailedError stores operation in context."""

    def test_default_code(self):
        err = TransactionFailedError("write failed", operation="INSERT")
        assert err.code == "TRANSACTION_FAILED"

    def test_operation_in_context(self):
        err = TransactionFailedError("write failed", operation="INSERT")
        assert err.context.get("operation") == "INSERT"

    def test_repr_has_operation_context(self):
        err = TransactionFailedError("write failed", operation="INSERT")
        r = repr(err)
        assert "context" in r
        assert "INSERT" in r
