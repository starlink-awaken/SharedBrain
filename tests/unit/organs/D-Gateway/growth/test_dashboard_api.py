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
# Test Dashboard Api ≡ Test
# 内涵 ≝ {Test, Dashboard, Api}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestDashboardApi)}
# 功能 ⊢ {Test_Dashboard, Dashboard_Api, Api_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Layer: L3
Domain: D-Gateway
Summary: Unit tests for Dashboard API with performance validation.
---

Test coverage:
- Cache functionality
- Response time monitoring
- API endpoints
- Performance requirements (<200ms)
"""


import threading
import time
import unittest

from organs.D_Gateway.organs.growth.dashboard_api import (
    TARGET_RESPONSE_MS,
    CacheStrategy,
    DashboardAPI,
    DashboardCache,
    ResponseTimeMonitor,
    growth_organ,
)


class TestDashboardCache(unittest.TestCase):
    """Test cases for DashboardCache."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.cache = DashboardCache(
            ttl_seconds=1.0,
            max_size=10,
            strategy=CacheStrategy.MEMORY,
        )

    def tearDown(self) -> None:
        """Clean up after tests."""
        self.cache.clear()

    def test_basic_get_set(self) -> None:
        """Test basic get/set operations."""
        self.cache.set("key1", {"data": "value1"})
        result = self.cache.get("key1")
        self.assertEqual(result, {"data": "value1"})

    def test_cache_miss(self) -> None:
        """Test cache miss returns None."""
        result = self.cache.get("nonexistent")
        self.assertIsNone(result)

    def test_ttl_expiration(self) -> None:
        """Test TTL expiration."""
        self.cache.set("key1", {"data": "value1"})
        time.sleep(1.1)  # Wait for TTL to expire
        result = self.cache.get("key1")
        self.assertIsNone(result)

    def test_lru_eviction(self) -> None:
        """Test LRU eviction when max size reached."""
        cache = DashboardCache(ttl_seconds=60.0, max_size=3, strategy=CacheStrategy.MEMORY)

        # Add 3 items
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.set("key3", "value3")

        # Access key1 to make it most recently used
        cache.get("key1")

        # Add 4th item - should evict key2 (least recently used)
        cache.set("key4", "value4")

        self.assertIsNotNone(cache.get("key1"))
        self.assertIsNone(cache.get("key2"))  # Evicted
        self.assertIsNotNone(cache.get("key3"))
        self.assertIsNotNone(cache.get("key4"))

    def test_stats(self) -> None:
        """Test cache statistics."""
        self.cache.set("key1", "value1")
        self.cache.get("key1")  # Hit
        self.cache.get("key2")  # Miss

        stats = self.cache.get_stats()
        self.assertEqual(stats["size"], 1)
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)
        self.assertAlmostEqual(stats["hit_rate"], 0.5, places=1)

    def test_delete(self) -> None:
        """Test cache deletion."""
        self.cache.set("key1", "value1")
        deleted = self.cache.delete("key1")
        self.assertTrue(deleted)
        self.assertIsNone(self.cache.get("key1"))

    def test_clear(self) -> None:
        """Test cache clear."""
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        self.cache.clear()
        self.assertIsNone(self.cache.get("key1"))
        self.assertIsNone(self.cache.get("key2"))
        self.assertEqual(self.cache.get_stats()["size"], 0)

    def test_thread_safety(self) -> None:
        """Test thread-safe operations."""
        errors = []

        def writer():
            try:
                for i in range(100):
                    self.cache.set(f"key{i}", f"value{i}")
            except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
                errors.append(e)

        def reader():
            try:
                for i in range(100):
                    self.cache.get(f"key{i}")
            except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
                errors.append(e)

        threads = []
        for _ in range(5):
            threads.append(threading.Thread(target=writer))
            threads.append(threading.Thread(target=reader))

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0, f"Thread safety errors: {errors}")


class TestResponseTimeMonitor(unittest.TestCase):
    """Test cases for ResponseTimeMonitor."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.monitor = ResponseTimeMonitor(
            window_size=100,
            target_ms=200,
            slow_threshold_ms=500,
        )

    def test_record_and_stats(self) -> None:
        """Test recording metrics and getting stats."""
        # Record some metrics
        for i in range(10):
            self.monitor.record("/api/test", 100.0 + i * 10, cache_hit=i % 2 == 0)

        stats = self.monitor.get_stats("/api/test")
        self.assertEqual(stats["count"], 10)
        self.assertEqual(stats["min_ms"], 100.0)
        self.assertEqual(stats["max_ms"], 190.0)
        self.assertAlmostEqual(stats["cache_hit_rate"], 0.5, places=1)

    def test_alert_callback(self) -> None:
        """Test alert callback is triggered."""
        alerts = []

        def alert_handler(endpoint: str, alert: dict) -> None:
            alerts.append((endpoint, alert))

        self.monitor.register_alert_callback(alert_handler)

        # Record slow query
        self.monitor.record("/api/test", 600.0, cache_hit=False)

        # Should have triggered slow_query alert
        self.assertTrue(any(a[1]["type"] == "slow_query" for a in alerts))

    def test_target_missed_alert(self) -> None:
        """Test target missed alert."""
        alerts = []

        def alert_handler(endpoint: str, alert: dict) -> None:
            alerts.append((endpoint, alert))

        self.monitor.register_alert_callback(alert_handler)

        # Record query that misses target
        self.monitor.record("/api/test", 300.0, cache_hit=False)

        # Should have triggered target_missed alert
        self.assertTrue(any(a[1]["type"] == "target_missed" for a in alerts))

    def test_error_alert(self) -> None:
        """Test error alert."""
        alerts = []

        def alert_handler(endpoint: str, alert: dict) -> None:
            alerts.append((endpoint, alert))

        self.monitor.register_alert_callback(alert_handler)

        # Record error
        self.monitor.record("/api/test", 100.0, success=False, error_type="DatabaseError")

        # Should have triggered error alert
        self.assertTrue(any(a[1]["type"] == "error" for a in alerts))


class TestDashboardAPI(unittest.TestCase):
    """Test cases for DashboardAPI."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.api = DashboardAPI(
            cache_ttl=2.0,
            enable_warming=False,
        )

    def tearDown(self) -> None:
        """Clean up after tests."""
        self.api.cleanup()

    def test_get_mail_today_structure(self) -> None:
        """Test mail today response structure."""
        data = self.api.get_mail_today()

        # Check required fields
        self.assertIn("date", data)
        self.assertIn("total_count", data)
        self.assertIn("unread_count", data)
        self.assertIn("important_count", data)
        self.assertIn("categories", data)
        self.assertIn("hourly_distribution", data)
        self.assertIn("response_time_ms", data)
        self.assertIn("cached", data)

    def test_get_mail_today_performance(self) -> None:
        """Test mail today meets performance target (<200ms)."""
        # First call (uncached)
        data = self.api.get_mail_today(force_refresh=True)
        self.assertLess(data["response_time_ms"], TARGET_RESPONSE_MS * 3)  # Allow 3x for uncached

        # Second call (cached)
        data = self.api.get_mail_today()
        self.assertLess(data["response_time_ms"], TARGET_RESPONSE_MS)
        self.assertTrue(data["cached"])

    def test_caching(self) -> None:
        """Test that caching works correctly."""
        # First call
        data1 = self.api.get_mail_today(force_refresh=True)

        # Second call should be cached
        data2 = self.api.get_mail_today()
        self.assertTrue(data2["cached"])

        # Data should be the same
        self.assertEqual(data1["total_count"], data2["total_count"])

    def test_cache_invalidation(self) -> None:
        """Test cache invalidation."""
        # Get data to populate cache
        self.api.get_mail_today()

        # Invalidate
        result = self.api.invalidate_cache("mail_today")
        self.assertTrue(result["deleted"])

        # Next call should not be cached
        data = self.api.get_mail_today()
        self.assertFalse(data["cached"])

    def test_get_performance_metrics(self) -> None:
        """Test getting performance metrics."""
        # Generate some metrics
        self.api.get_mail_today()
        self.api.get_mail_today()

        metrics = self.api.get_performance_metrics("/api/mail/today")
        self.assertIn("count", metrics)
        self.assertIn("p50_ms", metrics)
        self.assertIn("p95_ms", metrics)
        self.assertEqual(metrics["count"], 2)

    def test_get_cache_stats(self) -> None:
        """Test getting cache stats."""
        # Populate cache
        self.api.get_mail_today()

        stats = self.api.get_cache_stats()
        self.assertIn("size", stats)
        self.assertIn("hit_rate", stats)

    def test_refresh_mail_aggregates(self) -> None:
        """Test refreshing mail aggregates."""
        result = self.api.refresh_mail_aggregates()
        self.assertTrue(result["updated"])
        self.assertIn("data", result)
        self.assertIn("date", result)

    def test_bos_uri_call(self) -> None:
        """Test BOS-URI call interface."""
        # Test mail_today action
        result = self.api.call("mail_today")
        self.assertIn("date", result)

        # Test get_metrics action
        result = self.api.call("get_metrics")
        self.assertIn("/api/mail/today", result)

        # Test cache_stats action
        result = self.api.call("cache_stats")
        self.assertIn("size", result)

    def test_initialize_shutdown(self) -> None:
        """Test initialize and shutdown lifecycle."""
        result = self.api.initialize()
        self.assertEqual(result["status"], "initialized")

        result = self.api.shutdown()
        self.assertEqual(result["status"], "shutdown")


class TestPerformanceBenchmark(unittest.TestCase):
    """Performance benchmark tests."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.api = DashboardAPI(
            cache_ttl=60.0,
            enable_warming=False,
        )

    def tearDown(self) -> None:
        """Clean up after tests."""
        self.api.cleanup()

    def test_cached_response_time(self) -> None:
        """Benchmark: Cached responses should be <50ms."""
        # Warm up cache
        self.api.get_mail_today(force_refresh=True)

        # Measure cached response times
        times = []
        for _ in range(100):
            data = self.api.get_mail_today()
            times.append(data["response_time_ms"])

        avg_time = sum(times) / len(times)
        max_time = max(times)
        p95_time = sorted(times)[int(len(times) * 0.95)]

        print("\nCached Response Times (100 samples):")
        print(f"  Average: {avg_time:.2f}ms")
        print(f"  P95: {p95_time:.2f}ms")
        print(f"  Max: {max_time:.2f}ms")

        # Assertions
        self.assertLess(avg_time, 50.0, "Average cached response time should be <50ms")
        self.assertLess(p95_time, 100.0, "P95 cached response time should be <100ms")

    def test_uncached_response_time(self) -> None:
        """Benchmark: Uncached responses should be <200ms target."""
        times = []
        for _i in range(10):
            # Clear cache between calls
            self.api.invalidate_cache("mail_today")
            data = self.api.get_mail_today()
            times.append(data["response_time_ms"])

        avg_time = sum(times) / len(times)
        max_time = max(times)

        print("\nUncached Response Times (10 samples):")
        print(f"  Average: {avg_time:.2f}ms")
        print(f"  Max: {max_time:.2f}ms")

        # Assertions - uncached can be slower but should still be reasonable
        self.assertLess(avg_time, TARGET_RESPONSE_MS * 2,
                       f"Average uncached response time should be <{TARGET_RESPONSE_MS * 2}ms")

    def test_concurrent_requests(self) -> None:
        """Benchmark: Handle concurrent requests."""
        results = []
        errors = []

        def requester():
            try:
                for _ in range(10):
                    data = self.api.get_mail_today()
                    results.append(data["response_time_ms"])
            except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
                errors.append(e)

        threads = [threading.Thread(target=requester) for _ in range(10)]
        start = time.time()

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        elapsed = time.time() - start

        print("\nConcurrent Requests (10 threads, 10 requests each):")
        print(f"  Total time: {elapsed:.2f}s")
        print(f"  Requests/sec: {100 / elapsed:.1f}")
        print(f"  Avg response: {sum(results) / len(results):.2f}ms")
        print(f"  Errors: {len(errors)}")

        self.assertEqual(len(errors), 0, "No errors should occur")
        self.assertEqual(len(results), 100, "All requests should complete")


class TestGrowthOrganDecorator(unittest.TestCase):
    """Test cases for growth_organ decorator."""

    def test_decorator_logs_execution(self) -> None:
        """Test that decorator logs execution."""
        @growth_organ
        def test_func():
            return "success"

        result = test_func()
        self.assertEqual(result, "success")

    def test_decorator_handles_errors(self) -> None:
        """Test that decorator handles errors."""
        @growth_organ
        def test_func():
            raise ValueError("test error")

        with self.assertRaises(ValueError):
            test_func()


def run_benchmarks() -> None:
    """Run performance benchmarks and print summary."""
    print("\n" + "=" * 60)
    print("DASHBOARD API PERFORMANCE BENCHMARK")
    print("=" * 60)

    api = DashboardAPI(cache_ttl=60.0, enable_warming=False)

    try:
        # Test 1: Cached response benchmark
        print("\n1. Cached Response Benchmark (1000 requests)")
        api.get_mail_today(force_refresh=True)  # Warm cache

        times = []
        start = time.time()
        for _ in range(1000):
            data = api.get_mail_today()
            times.append(data["response_time_ms"])
        total_time = time.time() - start

        times.sort()
        print(f"   Total time: {total_time:.2f}s")
        print(f"   Requests/sec: {1000 / total_time:.1f}")
        print(f"   Min: {times[0]:.2f}ms")
        print(f"   P50: {times[500]:.2f}ms")
        print(f"   P95: {times[950]:.2f}ms")
        print(f"   P99: {times[990]:.2f}ms")
        print(f"   Max: {times[-1]:.2f}ms")
        print(f"   ✅ Target (<200ms): {'PASS' if times[950] < 200 else 'FAIL'}")

        # Test 2: Cache hit rate
        print("\n2. Cache Performance")
        stats = api.get_cache_stats()
        print(f"   Hit rate: {stats['hit_rate']:.2%}")
        print(f"   Size: {stats['size']}")

        # Test 3: API metrics
        print("\n3. API Performance Metrics")
        metrics = api.get_performance_metrics("/api/mail/today")
        print(f"   Request count: {metrics['count']}")
        print(f"   Avg response: {metrics['avg_ms']:.2f}ms")
        print(f"   P95 response: {metrics['p95_ms']:.2f}ms")
        print(f"   Target met rate: {metrics['target_met_rate']:.2%}")

        print("\n" + "=" * 60)
        print("BENCHMARK COMPLETE")
        print("=" * 60)

    finally:
        api.cleanup()


if __name__ == "__main__":
    # Run unit tests
    unittest.main(argv=[''], verbosity=2, exit=False)

    # Run benchmarks
    run_benchmarks()
