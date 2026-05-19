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
# Test Redis Queue Extended ≡ Test
# 内涵 ≝ {Test, Redis, Queue, Extended}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestRedisQueueExtended)}
# 功能 ⊢ {Test_Redis, Redis_Queue, Queue_Init}
# =============================================================================

"""
Extended unit tests for RedisMessageQueue — covers is_available, enqueue,
dequeue, queue_length with mocked Redis client.
"""
import json
import sys
from unittest.mock import MagicMock, patch

from organs.D_Gateway.organs.redis_message_queue import REDIS_QUEUE_PREFIX, RedisMessageQueue

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_redis_mock():
    """Return a mock Redis client that passes .ping()."""
    client = MagicMock()
    client.ping.return_value = True
    return client


def _make_queue_with_mock_redis(queue_name: str = "test"):
    """Create a RedisMessageQueue backed by a mock Redis client."""
    mock_redis = _make_redis_mock()
    q = RedisMessageQueue.__new__(RedisMessageQueue)
    q._queue_name = queue_name
    q._redis = mock_redis
    q._available = True
    return q, mock_redis


# ---------------------------------------------------------------------------
# Tests: unavailable when no URL
# ---------------------------------------------------------------------------


class TestRedisMessageQueueUnavailable:
    def test_not_available_when_no_url(self, monkeypatch):
        monkeypatch.delenv("BOS_REDIS_URL", raising=False)
        import organs.D_Gateway.organs.redis_message_queue as mod

        original = mod.REDIS_URL
        mod.REDIS_URL = ""
        q = RedisMessageQueue("tasks")
        assert q.is_available is False
        mod.REDIS_URL = original

    def test_enqueue_returns_false_when_unavailable(self):
        q = RedisMessageQueue.__new__(RedisMessageQueue)
        q._queue_name = "test"
        q._redis = None
        q._available = False
        assert q.enqueue({"task": "do"}) is False

    def test_dequeue_returns_none_when_unavailable(self):
        q = RedisMessageQueue.__new__(RedisMessageQueue)
        q._queue_name = "test"
        q._redis = None
        q._available = False
        assert q.dequeue() is None

    def test_queue_length_returns_neg1_when_unavailable(self):
        q = RedisMessageQueue.__new__(RedisMessageQueue)
        q._queue_name = "test"
        q._redis = None
        q._available = False
        assert q.queue_length() == -1


# ---------------------------------------------------------------------------
# Tests: available with mocked Redis
# ---------------------------------------------------------------------------


class TestRedisMessageQueueAvailable:
    def test_is_available_true_with_redis(self):
        q, _ = _make_queue_with_mock_redis()
        assert q.is_available is True

    def test_enqueue_success(self):
        q, mock_redis = _make_queue_with_mock_redis("jobs")
        mock_redis.lpush.return_value = 1
        result = q.enqueue({"job_id": "j1", "type": "run"})
        assert result is True
        expected_key = f"{REDIS_QUEUE_PREFIX}jobs"
        mock_redis.lpush.assert_called_once_with(
            expected_key, json.dumps({"job_id": "j1", "type": "run"})
        )

    def test_enqueue_redis_error_returns_false(self):
        q, mock_redis = _make_queue_with_mock_redis()
        mock_redis.lpush.side_effect = Exception("connection lost")
        assert q.enqueue({"x": 1}) is False

    def test_dequeue_returns_message(self):
        q, mock_redis = _make_queue_with_mock_redis("jobs")
        msg = {"job_id": "j2", "type": "run"}
        mock_redis.brpop.return_value = (f"{REDIS_QUEUE_PREFIX}jobs", json.dumps(msg))
        result = q.dequeue(timeout=1.0)
        assert result == msg

    def test_dequeue_returns_none_when_empty(self):
        q, mock_redis = _make_queue_with_mock_redis()
        mock_redis.brpop.return_value = None
        result = q.dequeue()
        assert result is None

    def test_dequeue_redis_error_returns_none(self):
        q, mock_redis = _make_queue_with_mock_redis()
        mock_redis.brpop.side_effect = Exception("timeout")
        assert q.dequeue() is None

    def test_queue_length_success(self):
        q, mock_redis = _make_queue_with_mock_redis("jobs")
        mock_redis.llen.return_value = 7
        assert q.queue_length() == 7

    def test_queue_length_redis_error_returns_neg1(self):
        q, mock_redis = _make_queue_with_mock_redis()
        mock_redis.llen.side_effect = Exception("error")
        assert q.queue_length() == -1

    def test_enqueue_priority_ignored(self):
        """Priority is currently unused; enqueue should succeed regardless."""
        q, mock_redis = _make_queue_with_mock_redis()
        mock_redis.lpush.return_value = 1
        result = q.enqueue({"v": 1}, priority=99)
        assert result is True

    def test_queue_key_uses_prefix(self):
        q, mock_redis = _make_queue_with_mock_redis("myqueue")
        mock_redis.lpush.return_value = 1
        q.enqueue({"d": 1})
        call_key = mock_redis.lpush.call_args[0][0]
        assert call_key.startswith(REDIS_QUEUE_PREFIX)
        assert "myqueue" in call_key


# ---------------------------------------------------------------------------
# Tests: _connect with retry (mock redis module)
# ---------------------------------------------------------------------------


class TestRedisConnect:
    def test_connect_with_redis_unavailable_after_retries(self, monkeypatch):
        """When Redis raises on all 3 attempts, is_available should be False."""
        import organs.D_Gateway.organs.redis_message_queue as mod

        original_url = mod.REDIS_URL
        mod.REDIS_URL = "redis://localhost:9999/0"  # unlikely to be running

        # Mock time.sleep so we don't wait
        mock_redis_module = MagicMock()
        mock_client = MagicMock()
        mock_client.ping.side_effect = ConnectionRefusedError("refused")
        mock_redis_module.from_url.return_value = mock_client

        with patch.dict(sys.modules, {"redis": mock_redis_module}):
            with patch("time.sleep", return_value=None):
                q = RedisMessageQueue("test")

        assert q.is_available is False
        mod.REDIS_URL = original_url

    def test_connect_with_redis_package_missing(self, monkeypatch):
        """If redis package isn't installed, is_available should be False."""
        import organs.D_Gateway.organs.redis_message_queue as mod

        original_url = mod.REDIS_URL
        mod.REDIS_URL = "redis://localhost:6379/0"

        with patch.dict(sys.modules, {"redis": None}):
            q = RedisMessageQueue("test")

        assert q.is_available is False
        mod.REDIS_URL = original_url
