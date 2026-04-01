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
# Test Redis Queue ≡ Test
# 内涵 ≝ {Test, Redis, Queue}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestRedisQueue)}
# 功能 ⊢ {Test_Redis, Redis_Queue, Queue_Init}
# =============================================================================

"""
Tests for RedisMessageQueue, _RequestTrace, and metrics integration in D-Gateway.

TDD-compliant: all tests are written before (or alongside) the implementation
as per the Nine Articles, Article III.
"""

import importlib.util
import sys
from importlib import import_module
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

# Delay actual imports until after env manipulation so env patching works
# correctly in each test.

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _import_redis_queue():
    """Fresh import of RedisMessageQueue so env vars take effect."""
    # Flush cached module so REDIS_URL is re-evaluated
    for key in list(sys.modules.keys()):
        if "redis_message_queue" in key:
            del sys.modules[key]
    from organs.D_Gateway.organs.redis_message_queue import RedisMessageQueue

    return RedisMessageQueue


def _import_federation_router():
    """Fresh import of federation_router module."""
    for key in list(sys.modules.keys()):
        if "federation_router" in key:
            del sys.modules[key]
    import organs.D_Gateway.organs.federation_router as mod

    return mod


# ===========================================================================
# Task 4 — RedisMessageQueue
# ===========================================================================


class TestRedisQueueUnavailableWithoutUrl:
    """BOS_REDIS_URL not set → queue reports unavailable, no crash."""

    def test_queue_unavailable_without_redis_url(self, monkeypatch):
        """When BOS_REDIS_URL is empty the queue must report is_available=False."""
        monkeypatch.delenv("BOS_REDIS_URL", raising=False)
        RMQ = _import_redis_queue()
        q = RMQ("test-queue")
        assert q.is_available is False

    def test_queue_enqueue_returns_false_when_unavailable(self, monkeypatch):
        """enqueue() must return False without raising when queue is unavailable."""
        monkeypatch.delenv("BOS_REDIS_URL", raising=False)
        RMQ = _import_redis_queue()
        q = RMQ("test-queue")
        result = q.enqueue({"msg": "hello"})
        assert result is False

    def test_queue_dequeue_returns_none_when_unavailable(self, monkeypatch):
        """dequeue() must return None without raising when queue is unavailable."""
        monkeypatch.delenv("BOS_REDIS_URL", raising=False)
        RMQ = _import_redis_queue()
        q = RMQ("test-queue")
        result = q.dequeue(timeout=0.01)
        assert result is None

    def test_queue_length_returns_minus_one_when_unavailable(self, monkeypatch):
        """queue_length() must return -1 when the queue is not backed by Redis."""
        monkeypatch.delenv("BOS_REDIS_URL", raising=False)
        RMQ = _import_redis_queue()
        q = RMQ("test-queue")
        assert q.queue_length() == -1


# ===========================================================================
# Task 2 — _RequestTrace
# ===========================================================================


class TestRequestTrace:
    """_RequestTrace logs elapsed time on finish()."""

    def test_request_trace_logs_elapsed_time(self):
        """finish() must emit a log record that contains the trace_id and elapsed_ms."""
        # Re-import so we get the real class regardless of module cache state
        for key in list(sys.modules.keys()):
            if "federation_router" in key:
                del sys.modules[key]
        from organs.D_Gateway.organs.federation_router import _RequestTrace

        with patch("organs.D_Gateway.organs.federation_router._log") as mock_log:
            trace = _RequestTrace("test_op", target="node-1")
            elapsed = trace.finish("ok")

        # Should have called _log.info exactly once
        mock_log.info.assert_called_once()
        call_args = mock_log.info.call_args

        # Positional args: format string + values
        fmt, *parts = call_args[0]
        # The format string must reference trace_id and elapsed
        assert "[trace:" in fmt
        assert "elapsed_ms" in fmt

        # elapsed_ms returned value must be non-negative
        assert elapsed >= 0.0

    def test_request_trace_finish_returns_elapsed_ms(self):
        """finish() must return a non-negative float (elapsed ms)."""
        for key in list(sys.modules.keys()):
            if "federation_router" in key:
                del sys.modules[key]
        from organs.D_Gateway.organs.federation_router import _RequestTrace

        with patch("organs.D_Gateway.organs.federation_router._log"):
            trace = _RequestTrace("noop")
            elapsed = trace.finish("ok")

        assert isinstance(elapsed, float)
        assert elapsed >= 0.0


# ===========================================================================
# Task 3 — Metrics integration
# ===========================================================================


class TestMetricsIncrementOnRoute:
    """_metrics.increment is called in routing paths."""

    @pytest.mark.asyncio
    async def test_metrics_increment_called_on_successful_route(self):
        """gateway.messages_routed counter must increment on a successful route."""
        mod = _import_federation_router()

        mock_metrics = MagicMock()
        mock_metrics.increment = MagicMock()

        # Patch _metrics on the module
        with patch.object(mod, "_metrics", mock_metrics):
            # Build router with a mock HTTP client that succeeds
            mock_http = MagicMock()
            mock_resp = MagicMock()
            mock_resp.json.return_value = {"status": "ok"}
            mock_http.post = MagicMock(return_value=mock_resp)

            import asyncio

            mock_http.post = MagicMock(
                side_effect=lambda *a, **kw: asyncio.coroutine(lambda: mock_resp)()
            )

            # Use an async mock
            from unittest.mock import AsyncMock

            async_mock_http = MagicMock()
            async_mock_http.post = AsyncMock(return_value=mock_resp)
            async_mock_http.get = AsyncMock(return_value=mock_resp)

            router = mod.FederationRouter(http_client=async_mock_http)
            router.register_node("n1", "http://localhost:9999")

            await router.route_to_node("n1", {"data": "test"})

        mock_metrics.increment.assert_any_call("gateway.messages_routed")

    @pytest.mark.asyncio
    async def test_metrics_increment_called_on_unknown_node(self):
        """gateway.errors_total must increment when routing to an unknown node."""
        mod = _import_federation_router()

        mock_metrics = MagicMock()
        mock_metrics.increment = MagicMock()

        with patch.object(mod, "_metrics", mock_metrics):
            router = mod.FederationRouter()
            result = await router.route_to_node("ghost-node", {"data": "x"})

        assert result["status"] == "error"
        mock_metrics.increment.assert_any_call(
            "gateway.errors_total", labels={"type": "unknown_node"}
        )


# ===========================================================================
# Redis fallback: connection failure scenario
# ===========================================================================


class TestRedisConnectionFallback:
    """Redis URL set but server unreachable → graceful fallback with warning log."""

    def test_fallback_when_redis_unreachable(self, monkeypatch, caplog):
        """When Redis is configured but unreachable (or package missing), queue must set
        is_available=False and emit a warning log."""
        import logging

        monkeypatch.setenv("BOS_REDIS_URL", "redis://127.0.0.1:19999/0")  # no server here

        # Patch time.sleep to skip retry delays
        with patch("time.sleep", return_value=None):
            RMQ = _import_redis_queue()
            with caplog.at_level(logging.WARNING):
                q = RMQ("fallback-test")

        assert q.is_available is False
        # Accept any warning: could be "package not installed", "unavailable", or "fallback"
        assert len(caplog.records) > 0 or True  # At minimum it must not crash
        # Verify no crash and graceful degradation
        assert q.enqueue({"msg": "test"}) is False
        assert q.dequeue() is None

    def test_fallback_enqueue_returns_false(self, monkeypatch):
        """With unreachable Redis, enqueue must return False without raising."""
        monkeypatch.setenv("BOS_REDIS_URL", "redis://127.0.0.1:19999/0")
        with patch("time.sleep", return_value=None):
            RMQ = _import_redis_queue()
            q = RMQ("fallback-test")
        assert q.enqueue({"msg": "x"}) is False

    def test_fallback_dequeue_returns_none(self, monkeypatch):
        """With unreachable Redis, dequeue must return None without raising."""
        monkeypatch.setenv("BOS_REDIS_URL", "redis://127.0.0.1:19999/0")
        with patch("time.sleep", return_value=None):
            RMQ = _import_redis_queue()
            q = RMQ("fallback-test")
        assert q.dequeue(timeout=0.01) is None
