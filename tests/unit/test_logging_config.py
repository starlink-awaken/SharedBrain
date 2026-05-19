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
# Test Logging Config ≡ Test
# 内涵 ≝ {Test, Logging, Config}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLoggingConfig)}
# 功能 ⊢ {Test_Logging, Logging_Config, Config_Init}
# =============================================================================

"""
Unit tests for nucleus/interfaces/logging_config.py

Coverage:
- JSON output validity
- Required fields presence
- Context injection via log_context()
- ContextVar isolation across coroutines
- setup_logging() idempotency and return type
- get_logger() naming convention
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import asyncio
import io
import json
import logging

from nucleus.Z_Spore.interfaces.logging_config import (
    BOSContextFilter,
    BOSJsonFormatter,
    _configured_loggers,
    _ctx_intent_id,
    _ctx_session_id,
    _ctx_task_id,
    _ctx_worker_id,
    get_logger,
    log_context,
    setup_logging,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_stream_logger(component: str = "test") -> tuple[logging.Logger, io.StringIO]:
    """Return a fresh logger wired to a StringIO stream (JSON Lines)."""
    stream = io.StringIO()
    fmt = BOSJsonFormatter(component=component)
    ctx_filter = BOSContextFilter()

    handler = logging.StreamHandler(stream)
    handler.setFormatter(fmt)
    handler.addFilter(ctx_filter)

    logger_name = f"bos._test_{component}_{id(stream)}"
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.handlers.clear()
    logger.addHandler(handler)

    return logger, stream


def _last_json(stream: io.StringIO) -> dict:
    """Return the last JSON record written to *stream*."""
    stream.seek(0)
    lines = [line.strip() for line in stream.readlines() if line.strip()]
    assert lines, "No log output found in stream"
    return json.loads(lines[-1])


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestJsonFormatOutput:
    """test_json_format_output — verify every emitted line is valid JSON."""

    def test_json_format_output(self) -> None:
        logger, stream = _make_stream_logger("format-test")
        logger.info("hello world")

        stream.seek(0)
        lines = [line.strip() for line in stream.readlines() if line.strip()]
        assert len(lines) >= 1, "Expected at least one log line"

        for line in lines:
            parsed = json.loads(line)  # raises if invalid JSON
            assert isinstance(parsed, dict)

    def test_multiple_lines_all_valid_json(self) -> None:
        logger, stream = _make_stream_logger("multi-test")
        for msg in ("alpha", "beta", "gamma"):
            logger.debug(msg)

        stream.seek(0)
        lines = [line.strip() for line in stream.readlines() if line.strip()]
        assert len(lines) == 3
        for line in lines:
            json.loads(line)  # must not raise


class TestRequiredFieldsPresent:
    """test_required_fields_present — timestamp/level/message/component must exist."""

    def test_required_fields_present(self) -> None:
        logger, stream = _make_stream_logger("fields-test")
        logger.warning("check fields")

        record = _last_json(stream)
        for field in ("timestamp", "level", "message", "component", "logger"):
            assert field in record, f"Missing required field: {field}"

    def test_timestamp_is_iso8601(self) -> None:
        logger, stream = _make_stream_logger("ts-test")
        logger.info("ts check")

        record = _last_json(stream)
        ts = record["timestamp"]
        # Should end with 'Z' (UTC) and contain 'T'
        assert ts.endswith("Z"), f"Timestamp {ts!r} should end with 'Z'"
        assert "T" in ts, f"Timestamp {ts!r} missing 'T' separator"

    def test_level_matches_log_call(self) -> None:
        logger, stream = _make_stream_logger("level-test")
        logger.error("an error")

        record = _last_json(stream)
        assert record["level"] == "ERROR"

    def test_component_matches_formatter(self) -> None:
        logger, stream = _make_stream_logger("my-comp")
        logger.info("comp check")

        record = _last_json(stream)
        assert record["component"] == "my-comp"

    def test_message_content(self) -> None:
        logger, stream = _make_stream_logger("msg-test")
        logger.info("unique-message-xyz")

        record = _last_json(stream)
        assert "unique-message-xyz" in record["message"]


class TestContextInjection:
    """test_context_injection — log_context() must inject task_id/worker_id etc."""

    def test_context_injection_task_and_worker(self) -> None:
        logger, stream = _make_stream_logger("ctx-test")

        with log_context(task_id="task-abc", worker_id="wk-001"):
            logger.info("inside context")

        record = _last_json(stream)
        assert record["task_id"] == "task-abc"
        assert record["worker_id"] == "wk-001"

    def test_context_injection_all_fields(self) -> None:
        logger, stream = _make_stream_logger("ctx-all")

        with log_context(
            intent_id="int-1",
            task_id="tsk-2",
            worker_id="wk-3",
            session_id="sess-4",
        ):
            logger.info("all fields")

        record = _last_json(stream)
        assert record["intent_id"] == "int-1"
        assert record["task_id"] == "tsk-2"
        assert record["worker_id"] == "wk-3"
        assert record["session_id"] == "sess-4"

    def test_context_cleared_after_exit(self) -> None:
        logger, stream = _make_stream_logger("ctx-clear")

        with log_context(task_id="temp-task"):
            logger.info("inside")

        logger.info("outside")

        stream.seek(0)
        lines = [json.loads(line) for line in stream.readlines() if line.strip()]
        assert len(lines) == 2
        assert lines[0]["task_id"] == "temp-task"
        assert lines[1]["task_id"] == ""  # cleared after context exit

    def test_nested_contexts(self) -> None:
        logger, stream = _make_stream_logger("ctx-nested")

        with log_context(task_id="outer"):
            with log_context(task_id="inner"):
                logger.info("inner msg")
            logger.info("outer msg")

        stream.seek(0)
        lines = [json.loads(line) for line in stream.readlines() if line.strip()]
        assert lines[0]["task_id"] == "inner"
        assert lines[1]["task_id"] == "outer"


class TestContextIsolation:
    """test_context_isolation — ContextVar must not leak across coroutines."""

    def test_context_isolation_across_coroutines(self) -> None:
        """Two concurrent coroutines must not observe each other's context."""

        results: dict[str, str] = {}

        async def coro_a() -> None:
            with log_context(task_id="task-A"):
                await asyncio.sleep(0)  # yield to event loop
                results["A"] = _ctx_task_id.get()

        async def coro_b() -> None:
            with log_context(task_id="task-B"):
                await asyncio.sleep(0)
                results["B"] = _ctx_task_id.get()

        async def main() -> None:
            await asyncio.gather(coro_a(), coro_b())

        asyncio.run(main())
        assert results["A"] == "task-A"
        assert results["B"] == "task-B"

    def test_context_isolation_baseline_empty(self) -> None:
        """Outside any log_context, all ContextVars return empty string."""
        assert _ctx_task_id.get() == ""
        assert _ctx_worker_id.get() == ""
        assert _ctx_intent_id.get() == ""
        assert _ctx_session_id.get() == ""


class TestSetupLogging:
    """test_setup_logging_returns_logger — setup_logging() must return usable Logger."""

    def test_setup_logging_returns_logger(self) -> None:
        logger = setup_logging("setup-test-comp", level="DEBUG")
        assert isinstance(logger, logging.Logger)

    def test_setup_logging_is_idempotent(self) -> None:
        """Calling setup_logging twice for the same component must not duplicate handlers."""
        logger1 = setup_logging("idempotent-comp")
        handler_count = len(logger1.handlers)

        logger2 = setup_logging("idempotent-comp")
        assert logger1 is logger2
        assert len(logger2.handlers) == handler_count  # no new handlers added

    def test_setup_logging_level_respected(self) -> None:
        logger = setup_logging("level-comp", level="WARNING")
        assert logger.level == logging.WARNING

    def test_setup_logging_has_bos_context_filter(self) -> None:
        logger = setup_logging("filter-comp")
        all_filters = []
        for handler in logger.handlers:
            all_filters.extend(handler.filters)
        assert any(isinstance(f, BOSContextFilter) for f in all_filters)

    def test_setup_logging_json_output_uses_json_formatter(self, tmp_path, monkeypatch) -> None:
        monkeypatch.delenv("BOS_LOG_FORMAT", raising=False)
        # Use unique name to avoid idempotency cache
        comp = "json-fmt-comp-unique-99"
        _configured_loggers.discard(f"bos.{comp}")
        logger = setup_logging(comp, json_output=True)
        formatters = [h.formatter for h in logger.handlers]
        assert any(isinstance(f, BOSJsonFormatter) for f in formatters)
        _configured_loggers.discard(f"bos.{comp}")


class TestGetLogger:
    """test_get_logger_name — get_logger() must return logger named 'bos.<component>'."""

    def test_get_logger_name(self) -> None:
        logger = get_logger("execution")
        assert logger.name == "bos.execution"

    def test_get_logger_different_components(self) -> None:
        loggers = [get_logger(c) for c in ("memory", "genesis", "economy")]
        names = [logger.name for logger in loggers]
        assert "bos.memory" in names
        assert "bos.genesis" in names
        assert "bos.economy" in names

    def test_get_logger_is_logging_logger(self) -> None:
        logger = get_logger("policy")
        assert isinstance(logger, logging.Logger)

    def test_get_logger_same_instance_on_repeated_calls(self) -> None:
        a = get_logger("stable-comp")
        b = get_logger("stable-comp")
        assert a is b


class TestExcInfo:
    """Exception info should appear in JSON when exc_info is passed."""

    def test_exc_info_in_json(self) -> None:
        logger, stream = _make_stream_logger("exc-test")
        try:
            raise ValueError("something went wrong")
        except ValueError:
            logger.exception("caught exception")

        record = _last_json(stream)
        assert "exc_info" in record
        assert "ValueError" in record["exc_info"]
