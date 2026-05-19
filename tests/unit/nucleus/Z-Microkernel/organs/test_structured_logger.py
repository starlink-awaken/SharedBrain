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
# Test Structured Logger ≡ Test
# 内涵 ≝ {Test, Structured, Logger}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStructuredLogger)}
# 功能 ⊢ {Test_Structured, Structured_Logger, Logger_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import json

import pytest

from nucleus.Z_Microkernel.organs.structured_logger import (
    StructuredLogger,
)


@pytest.fixture()
def logger() -> StructuredLogger:
    lg = StructuredLogger(domain="test-domain")
    lg.initialize()
    return lg


class TestLogLevels:
    def test_info(self, logger: StructuredLogger):
        entry = logger.info("hello")
        assert entry.level == "INFO"
        assert entry.message == "hello"
        assert entry.domain == "test-domain"

    def test_warning(self, logger: StructuredLogger):
        entry = logger.warning("caution")
        assert entry.level == "WARNING"

    def test_error(self, logger: StructuredLogger):
        entry = logger.error("failure")
        assert entry.level == "ERROR"

    def test_debug(self, logger: StructuredLogger):
        entry = logger.debug("trace info")
        assert entry.level == "DEBUG"


class TestExtraKwargs:
    def test_extra_fields(self, logger: StructuredLogger):
        entry = logger.info("with extras", user_id="123", action="login")
        assert entry.extra["user_id"] == "123"
        assert entry.extra["action"] == "login"


class TestTraceBinding:
    def test_with_trace(self, logger: StructuredLogger):
        traced = logger.with_trace("trace-abc", "span-xyz")
        entry = traced.info("traced message")
        assert entry.trace_id == "trace-abc"
        assert entry.span_id == "span-xyz"

    def test_shared_buffer(self, logger: StructuredLogger):
        traced = logger.with_trace("t1", "s1")
        traced.info("from traced")
        logger.info("from base")
        assert len(logger.get_recent()) == 2


class TestBuffer:
    def test_get_recent(self, logger: StructuredLogger):
        for i in range(5):
            logger.info(f"msg-{i}")
        recent = logger.get_recent(3)
        assert len(recent) == 3
        assert recent[-1].message == "msg-4"

    def test_buffer_max_size(self):
        lg = StructuredLogger(domain="overflow")
        lg.initialize()
        for i in range(10_100):
            lg.info(f"msg-{i}")
        assert len(lg.get_recent(20_000)) == 10_000

    def test_get_recent_default(self, logger: StructuredLogger):
        for i in range(150):
            logger.info(f"m-{i}")
        assert len(logger.get_recent()) == 100


class TestSearch:
    def test_search_pattern(self, logger: StructuredLogger):
        logger.info("user login succeeded")
        logger.info("user logout")
        logger.error("user login failed")
        results = logger.search("login")
        assert len(results) == 2

    def test_search_with_level(self, logger: StructuredLogger):
        logger.info("ok operation")
        logger.error("bad operation")
        results = logger.search("operation", level="ERROR")
        assert len(results) == 1
        assert results[0].level == "ERROR"

    def test_search_regex(self, logger: StructuredLogger):
        logger.info("latency 42ms")
        logger.info("latency 100ms")
        logger.info("no match here")
        results = logger.search(r"latency \d+ms")
        assert len(results) == 2


class TestJsonSerialization:
    def test_to_json(self, logger: StructuredLogger):
        entry = logger.info("test", key="value")
        raw = StructuredLogger.to_json(entry)
        data = json.loads(raw)
        assert data["message"] == "test"
        assert data["level"] == "INFO"
        assert data["domain"] == "test-domain"
        assert data["extra"]["key"] == "value"

    def test_to_json_with_trace(self, logger: StructuredLogger):
        traced = logger.with_trace("t1", "s1")
        entry = traced.error("boom")
        data = json.loads(StructuredLogger.to_json(entry))
        assert data["trace_id"] == "t1"
        assert data["span_id"] == "s1"

    def test_to_json_includes_observability_envelope(self, logger: StructuredLogger):
        entry = logger.error("boom", operation="cleanup")
        data = json.loads(StructuredLogger.to_json(entry))
        envelope = data["observability"]
        assert envelope["signal"] == "log"
        assert envelope["status"] == "error"
        assert envelope["severity"] == "error"
        assert envelope["failure"]["message"] == "boom"
        assert envelope["context"]["operation"] == "cleanup"


class TestMembraneContract:
    def test_metadata(self, logger: StructuredLogger):
        assert logger.get_metadata()["organ"] == "StructuredLogger"

    def test_shutdown_clears(self, logger: StructuredLogger):
        logger.info("before")
        logger.shutdown()
        assert logger.get_recent() == []
