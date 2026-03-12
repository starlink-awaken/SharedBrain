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
# Test Logging Context ≡ Test
# 内涵 ≝ {Test, Logging, Context}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLoggingContext)}
# 功能 ⊢ {Test_Logging, Logging_Context, Context_Init}
# =============================================================================

"""
Unit tests for nucleus/Z-Microkernel/organs/logging_context.py

Covers:
- CorrelationFilter injects request_id and session_id into log records
- log_context sets and restores correlation IDs
- Nested log_context scopes are isolated
- get_logger attaches CorrelationFilter without duplicates
- get_request_id / get_session_id helpers reflect active context
"""

import logging
import sys
from pathlib import Path

# Make the organ importable without package installation.
ORGANS_DIR = Path(__file__).parents[5] / "nucleus" / "Z-Microkernel" / "organs"
if str(ORGANS_DIR) not in sys.path:
    sys.path.insert(0, str(ORGANS_DIR))

from logging_context import (  # noqa: E402
    CorrelationFilter,
    get_logger,
    get_request_id,
    get_session_id,
    log_context,
)

# ── helpers ───────────────────────────────────────────────────────────────────


class _CapturingHandler(logging.Handler):
    """In-memory handler that captures LogRecord objects."""

    def __init__(self):
        super().__init__()
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


# ── Test 1: CorrelationFilter stamps request_id and session_id ────────────────


def test_correlation_filter_stamps_ids_on_record():
    """CorrelationFilter must inject request_id and session_id onto log records."""
    logger = logging.getLogger("test.correlation_filter")
    logger.setLevel(logging.DEBUG)
    handler = _CapturingHandler()
    correlation_filter = CorrelationFilter()
    handler.addFilter(correlation_filter)
    logger.addHandler(handler)

    try:
        with log_context(request_id="req-abc", session_id="sess-xyz"):
            logger.info("inside context")

        assert len(handler.records) == 1
        record = handler.records[0]
        assert record.request_id == "req-abc"
        assert record.session_id == "sess-xyz"
    finally:
        logger.removeHandler(handler)


# ── Test 2: log_context restores previous values on exit ──────────────────────


def test_log_context_restores_values_on_exit():
    """IDs must revert to their previous values once log_context exits."""
    assert get_request_id() == ""
    assert get_session_id() == ""

    with log_context(request_id="req-outer", session_id="sess-outer"):
        assert get_request_id() == "req-outer"

    # After exit, IDs must be empty again.
    assert get_request_id() == ""
    assert get_session_id() == ""


# ── Test 3: Nested log_context scopes are fully isolated ─────────────────────


def test_log_context_nesting_is_isolated():
    """Inner log_context must not pollute the outer scope after it exits."""
    with log_context(request_id="outer-req", session_id="outer-sess"):
        assert get_request_id() == "outer-req"

        with log_context(request_id="inner-req", session_id="inner-sess"):
            assert get_request_id() == "inner-req"
            assert get_session_id() == "inner-sess"

        # Back in outer scope.
        assert get_request_id() == "outer-req"
        assert get_session_id() == "outer-sess"

    assert get_request_id() == ""
    assert get_session_id() == ""


# ── Test 4: get_logger attaches CorrelationFilter without duplicates ──────────


def test_get_logger_attaches_filter_once():
    """Calling get_logger multiple times must not add duplicate CorrelationFilters."""
    logger_name = "test.get_logger_dedup"
    # Ensure a clean slate.
    logging.Logger.manager.loggerDict.pop(logger_name, None)

    logger1 = get_logger(logger_name)
    logger2 = get_logger(logger_name)

    assert logger1 is logger2  # Same logger object.
    filters = [f for f in logger1.filters if isinstance(f, CorrelationFilter)]
    assert len(filters) == 1, f"Expected 1 CorrelationFilter, got {len(filters)}"


# ── Test 5: IDs are empty outside any log_context ─────────────────────────────


def test_ids_empty_outside_context():
    """get_request_id and get_session_id must return empty strings by default."""
    # Ensure we're not inside any log_context set by a previous test.
    assert get_request_id() == "", "request_id should be empty outside log_context"
    assert get_session_id() == "", "session_id should be empty outside log_context"
