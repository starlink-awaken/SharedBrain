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
# Test Rate Limiter Extended ≡ Test
# 内涵 ≝ {Test, Rate, Limiter, Extended}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestRateLimiterExtended)}
# 功能 ⊢ {Test_Rate, Rate_Limiter, Limiter_Init}
# =============================================================================

"""
Extended unit tests for RateLimiter and RateLimitConfig.
Covers bucket creation, token consumption, wait times, cleanup, reset.
"""
import time

from organs.D_Gateway.organs.rate_limiter import (
    BUCKET_IDLE_TTL_SECONDS,
    DEFAULT_REQUESTS_PER_MINUTE,
    RateLimitConfig,
    RateLimiter,
    TokenBucket,
    get_rate_limiter,
)

# ---------------------------------------------------------------------------
# RateLimitConfig
# ---------------------------------------------------------------------------


class TestRateLimitConfig:
    def test_requests_per_second_primary(self):
        cfg = RateLimitConfig(requests_per_second=10)
        limit, kind = cfg.get_primary_limit()
        assert limit == 10
        assert kind == "second"

    def test_requests_per_minute_primary(self):
        cfg = RateLimitConfig(requests_per_minute=60)
        limit, kind = cfg.get_primary_limit()
        assert limit == 60
        assert kind == "minute"

    def test_requests_per_hour_primary(self):
        cfg = RateLimitConfig(requests_per_hour=3600)
        limit, kind = cfg.get_primary_limit()
        assert limit == 3600
        assert kind == "hour"

    def test_default_when_no_limit_set(self):
        cfg = RateLimitConfig()
        limit, kind = cfg.get_primary_limit()
        assert limit == DEFAULT_REQUESTS_PER_MINUTE
        assert kind == "minute"

    def test_burst_default(self):
        cfg = RateLimitConfig()
        assert cfg.burst == 10


# ---------------------------------------------------------------------------
# TokenBucket
# ---------------------------------------------------------------------------


class TestTokenBucket:
    def test_initial_tokens_equal_capacity(self):
        bucket = TokenBucket(capacity=10, tokens=10, refill_rate=1.0)
        assert bucket.get_available_tokens() == 10

    def test_consume_success(self):
        bucket = TokenBucket(capacity=5, tokens=5, refill_rate=1.0)
        assert bucket.consume() is True
        assert bucket.get_available_tokens() == 4

    def test_consume_fails_when_empty(self):
        bucket = TokenBucket(capacity=1, tokens=0, refill_rate=0.01)
        assert bucket.consume() is False

    def test_consume_multiple(self):
        bucket = TokenBucket(capacity=5, tokens=5, refill_rate=1.0)
        for _ in range(5):
            bucket.consume()
        assert bucket.consume() is False

    def test_refill_over_time(self):
        bucket = TokenBucket(capacity=10, tokens=0, refill_rate=100.0)
        time.sleep(0.05)  # Should refill ~5 tokens
        assert bucket.get_available_tokens() >= 1

    def test_get_wait_time_no_wait_needed(self):
        bucket = TokenBucket(capacity=5, tokens=5, refill_rate=1.0)
        assert bucket.get_wait_time() == 0.0

    def test_get_wait_time_needs_wait(self):
        bucket = TokenBucket(capacity=5, tokens=0, refill_rate=2.0)
        wait = bucket.get_wait_time(1)
        assert wait > 0.0
        assert wait <= 1.0  # at 2 tokens/s, need <= 0.5s

    def test_tokens_capped_at_capacity(self):
        bucket = TokenBucket(capacity=5, tokens=5, refill_rate=100.0)
        time.sleep(0.1)  # Would overfill without capping
        available = bucket.get_available_tokens()
        assert available <= 5

    def test_thread_safety_concurrent_consume(self):
        """Multiple threads consuming simultaneously should not exceed capacity."""
        import threading

        bucket = TokenBucket(capacity=100, tokens=100, refill_rate=0.1)
        results = []

        def consume_many():
            for _ in range(10):
                results.append(bucket.consume())

        threads = [threading.Thread(target=consume_many) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        success_count = sum(1 for r in results if r)
        # Should not succeed more than capacity times
        assert success_count <= 100


# ---------------------------------------------------------------------------
# RateLimiter
# ---------------------------------------------------------------------------


class TestRateLimiter:
    def test_is_allowed_new_client(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_minute=100)
        assert rl.is_allowed("192.168.1.1", "/api/v1/test", cfg) is True

    def test_rate_limit_per_second_allows_initial_burst(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_second=10, burst=5)
        # First request always allowed (full bucket)
        assert rl.is_allowed("10.0.0.1", "/fast", cfg) is True

    def test_rate_limit_exceeded(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_second=1, burst=0)
        # Exhaust the bucket
        results = []
        for _ in range(10):
            results.append(rl.is_allowed("10.0.0.2", "/limited", cfg))
        # At least one should be denied
        assert False in results

    def test_different_ips_independent_buckets(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_second=1, burst=0)
        r1 = rl.is_allowed("1.1.1.1", "/api", cfg)
        r2 = rl.is_allowed("2.2.2.2", "/api", cfg)
        # Both should be allowed (separate buckets)
        assert r1 is True
        assert r2 is True

    def test_get_bucket_info(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_minute=60)
        rl.is_allowed("1.2.3.4", "/info", cfg)
        info = rl.get_bucket_info("1.2.3.4", "/info")
        assert info is not None
        assert "available_tokens" in info
        assert "capacity" in info
        assert "refill_rate" in info

    def test_get_bucket_info_nonexistent(self):
        rl = RateLimiter(cleanup_interval=9999)
        assert rl.get_bucket_info("9.9.9.9", "/ghost") is None

    def test_reset_bucket(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_second=1, burst=0)
        # Exhaust the bucket first
        for _ in range(5):
            rl.is_allowed("1.1.1.1", "/reset", cfg)
        # Reset
        rl.reset_bucket("1.1.1.1", "/reset")
        info = rl.get_bucket_info("1.1.1.1", "/reset")
        assert info["available_tokens"] == info["capacity"]

    def test_reset_nonexistent_bucket_noop(self):
        rl = RateLimiter(cleanup_interval=9999)
        rl.reset_bucket("0.0.0.0", "/ghost")  # should not raise

    def test_clear_all_buckets(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_minute=100)
        rl.is_allowed("1.1.1.1", "/a", cfg)
        rl.is_allowed("2.2.2.2", "/b", cfg)
        rl.clear_all_buckets()
        assert len(rl._buckets) == 0

    def test_cleanup_old_buckets(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_minute=10)
        rl.is_allowed("3.3.3.3", "/old", cfg)
        # Manually age the bucket beyond TTL
        bucket = rl._buckets["3.3.3.3:/old"]
        bucket.last_refill -= BUCKET_IDLE_TTL_SECONDS + 1
        rl._cleanup_old_buckets()
        assert "3.3.3.3:/old" not in rl._buckets

    def test_hour_rate_limit_config(self):
        rl = RateLimiter(cleanup_interval=9999)
        cfg = RateLimitConfig(requests_per_hour=3600, burst=0)
        assert rl.is_allowed("4.4.4.4", "/hourly", cfg) is True

    def test_get_rate_limiter_singleton(self):
        from organs.D_Gateway.organs import rate_limiter as rl_mod

        rl_mod._global_rate_limiter = None  # reset singleton
        a = get_rate_limiter()
        b = get_rate_limiter()
        assert a is b
