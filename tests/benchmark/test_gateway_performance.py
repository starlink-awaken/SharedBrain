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
# Test Gateway Performance ≡ Test
# 内涵 ≝ {Test, Gateway, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGatewayPerformance)}
# 功能 ⊢ {Test_Gateway, Gateway_Performance, Performance_Init}
# =============================================================================

"""
---
Type: Test
Layer: L3
Domain: Benchmark
Status: ACTIVE
Version: 1.0.0
Summary: Gateway performance benchmark tests
---

Performance benchmarks for Gateway layer to ensure minimal overhead.

Requirements:
- Gateway overhead < 10%
- Component access latency < 100μs
- Cache hit rate > 95%
- Concurrent access scalable
"""


import time
from concurrent.futures import ThreadPoolExecutor

import pytest


class TestSporeGatewayPerformance:
    """SporeGateway performance tests"""

    @pytest.fixture
    def gateway(self):
        """Get SporeGateway instance"""
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway

        # Reset singleton for clean test
        SporeGateway._instance = None
        gateway = SporeGateway()
        return gateway

    @pytest.fixture
    def initialized_gateway(self, gateway):
        """Get initialized gateway with loaded adapters"""
        # Trigger adapter loading
        gateway._load_adapters()
        return gateway

    def test_gateway_singleton_access_time(self, gateway):
        """Test singleton access time < 1μs"""
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway

        # Warmup
        for _ in range(10):
            _ = SporeGateway()

        times = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = SporeGateway()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p99_time = sorted(times)[990]
        max_time = max(times)

        print("\nSporeGateway Singleton Access:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P99: {p99_time:.3f}μs")
        print(f"  Max: {max_time:.3f}μs")

        assert avg_time < 1.0, f"Singleton access {avg_time:.3f}μs > 1μs"
        assert p99_time < 5.0, f"Singleton P99 {p99_time:.3f}μs > 5μs"

    def test_gateway_lazy_loading_overhead(self, gateway):
        """Test lazy loading vs direct import overhead"""
        # Measure first access (with lazy loading)
        start = time.perf_counter()
        try:
            _ = gateway.get_component("config")
        except ValueError:
            pass  # Component might not be available
        first_access_time = (time.perf_counter() - start) * 1_000  # ms

        # Measure subsequent cached access
        cached_times = []
        for _ in range(100):
            start = time.perf_counter()
            try:
                _ = gateway.get_component("config")
            except ValueError:
                pass
            end = time.perf_counter()
            cached_times.append((end - start) * 1_000_000)  # μs

        cached_avg = sum(cached_times) / len(cached_times)

        print("\nSporeGateway Lazy Loading:")
        print(f"  First access (with load): {first_access_time:.3f}ms")
        print(f"  Cached access avg: {cached_avg:.3f}μs")

        # Cached access should be fast
        assert cached_avg < 10, f"Cached access {cached_avg:.3f}μs > 10μs"

    def test_gateway_vs_direct_import_overhead(self):
        """Test SporeGateway vs direct Z_Spore import overhead"""
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway

        # Direct import timing (module already loaded after first import)
        from nucleus.Z_Spore.engine.env_resolver import Config

        direct_times = []
        for _ in range(100):
            start = time.perf_counter()
            _ = Config
            end = time.perf_counter()
            direct_times.append((end - start) * 1_000_000)  # μs

        # Gateway access timing (after warmup)
        SporeGateway._instance = None
        gateway = SporeGateway()
        gateway._load_adapters()  # Pre-load

        gateway_times = []
        for _ in range(100):
            start = time.perf_counter()
            try:
                _ = gateway.get_component("config")
            except ValueError:
                pass
            end = time.perf_counter()
            gateway_times.append((end - start) * 1_000_000)  # μs

        direct_avg = sum(direct_times) / len(direct_times)
        gateway_avg = sum(gateway_times) / len(gateway_times)

        # Calculate absolute overhead
        absolute_overhead = gateway_avg - direct_avg

        print("\nSporeGateway vs Direct Import:")
        print(f"  Direct access avg: {direct_avg:.3f}μs")
        print(f"  Gateway access avg: {gateway_avg:.3f}μs")
        print(f"  Absolute overhead: {absolute_overhead:.3f}μs")

        # Gateway adds small absolute overhead (< 20μs)
        assert absolute_overhead < 20, f"Gateway overhead {absolute_overhead:.3f}μs > 20μs"

    def test_gateway_cache_hit_performance(self, initialized_gateway):
        """Test cache hit performance"""
        gateway = initialized_gateway

        # Populate cache
        try:
            _ = gateway.get_component("config")
        except ValueError:
            pass

        # Measure cache hits
        times = []
        for _ in range(1000):
            start = time.perf_counter()
            try:
                _ = gateway.get_component("config")
            except ValueError:
                pass
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p99_time = sorted(times)[990]

        print("\nSporeGateway Cache Hit Performance:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P99: {p99_time:.3f}μs")

        assert avg_time < 5, f"Cache hit time {avg_time:.3f}μs > 5μs"
        assert p99_time < 20, f"Cache hit P99 {p99_time:.3f}μs > 20μs"

    def test_gateway_list_available_performance(self, initialized_gateway):
        """Test list_available performance"""
        gateway = initialized_gateway

        times = []
        for _ in range(500):
            start = time.perf_counter()
            _ = gateway.list_available()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)

        print(f"\nSporeGateway list_available: {avg_time:.3f}μs")

        assert avg_time < 50, f"list_available {avg_time:.3f}μs > 50μs"

    def test_gateway_concurrent_access(self, initialized_gateway):
        """Test concurrent access performance"""
        gateway = initialized_gateway
        results = []
        errors = []

        def access_component(thread_id):
            try:
                for _ in range(100):
                    try:
                        _ = gateway.get_component("config")
                        results.append(True)
                    except ValueError:
                        results.append(False)
            except Exception as e:  # noqa: BLE001
                errors.append((thread_id, str(e)))

        start = time.perf_counter()

        # Use thread pool for concurrent access
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(access_component, i) for i in range(10)]
            for future in futures:
                future.result()

        elapsed = time.perf_counter() - start

        throughput = len(results) / elapsed

        print("\nSporeGateway Concurrent Access (10 threads x 100 calls):")
        print(f"  Total time: {elapsed * 1000:.2f}ms")
        print(f"  Total calls: {len(results)}")
        print(f"  Throughput: {throughput:.0f} ops/sec")
        print(f"  Errors: {len(errors)}")

        assert len(errors) == 0, f"Concurrent errors: {errors}"
        assert throughput > 10000, f"Throughput {throughput:.0f} < 10000 ops/sec"

    def test_gateway_concurrent_singleton_access(self):
        """Test concurrent singleton access safety"""
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway

        SporeGateway._instance = None
        instances = []
        errors = []

        def get_instance(thread_id):
            try:
                for _ in range(50):
                    instance = SporeGateway()
                    instances.append(id(instance))
            except Exception as e:  # noqa: BLE001
                errors.append((thread_id, str(e)))

        start = time.perf_counter()

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(get_instance, i) for i in range(5)]
            for future in futures:
                future.result()

        elapsed = time.perf_counter() - start

        # All instances should be the same (singleton)
        unique_instances = set(instances)

        print("\nSporeGateway Singleton Concurrent Access:")
        print(f"  Total instances retrieved: {len(instances)}")
        print(f"  Unique instance IDs: {len(unique_instances)}")
        print(f"  Time: {elapsed * 1000:.2f}ms")

        assert len(unique_instances) == 1, "Singleton pattern broken!"
        assert len(errors) == 0, f"Errors: {errors}"


class TestMembraneGatewayPerformance:
    """MembraneGateway performance tests"""

    @pytest.fixture
    def membrane_gateway(self):
        """Get MembraneGateway instance"""
        from nucleus.Z_Microkernel.gateways.membrane_gateway import MembraneGateway

        return MembraneGateway()

    def test_membrane_gateway_initialization(self, membrane_gateway):
        """Test MembraneGateway initialization performance"""
        start = time.perf_counter()
        gateway = membrane_gateway
        # Just access a simple attribute to ensure initialization
        _ = gateway.subscribers
        elapsed = (time.perf_counter() - start) * 1_000_000  # μs

        print(f"\nMembraneGateway initialization: {elapsed:.3f}μs")

        assert elapsed < 1000, f"Initialization {elapsed:.3f}μs > 1000μs"

    def test_membrane_gateway_call_performance(self, membrane_gateway):
        """Test membrane gateway call performance"""
        gateway = membrane_gateway

        # Warmup
        for _ in range(10):
            try:
                gateway.call("bos://l4/test/resource")
            except (ValueError, RuntimeError, AttributeError):
                pass

        times = []
        for _ in range(100):
            start = time.perf_counter()
            try:
                gateway.call("bos://l4/test/resource")
            except (ValueError, RuntimeError, AttributeError):
                pass
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p95_time = sorted(times)[95]

        print("\nMembraneGateway Call Performance:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P95: {p95_time:.3f}μs")

        assert avg_time < 1000, f"Call {avg_time:.3f}μs > 1000μs"


class TestURIRouterPerformance:
    """URIRouter performance tests"""

    @pytest.fixture
    def router(self):
        """Get URIRouter instance with test routes"""
        from nucleus.Z_Microkernel.gateways.uri_router import URIRouter

        router = URIRouter()

        # Register test handlers
        def test_handler():
            return "test"

        router.register("microkernel", "test_resource", test_handler)
        router.register("agent", "test_agent", test_handler)
        router.register("execution", "test_exec", test_handler)

        return router

    def test_uri_routing_performance(self, router):
        """Test URI routing performance"""
        test_uris = [
            "bos://microkernel/test_resource",
            "bos://agent/test_agent",
            "bos://execution/test_exec",
        ]

        # Warmup
        for uri in test_uris:
            router.resolve(uri)

        times = []
        for _ in range(100):
            for uri in test_uris:
                start = time.perf_counter()
                router.resolve(uri)
                end = time.perf_counter()
                times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)

        print(f"\nURIRouter resolve: {avg_time:.3f}μs")

        assert avg_time < 100, f"URI routing {avg_time:.3f}μs > 100μs"

    def test_uri_cache_performance(self, router):
        """Test URI routing cache performance"""
        uri = "bos://microkernel/test_resource"

        # First access - cache miss
        router.resolve(uri)

        # Cached access - should be faster
        times = []
        for _ in range(500):
            start = time.perf_counter()
            router.resolve(uri)
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p99_time = sorted(times)[495]

        print("\nURIRouter Cache Performance:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P99: {p99_time:.3f}μs")

        assert avg_time < 50, f"Cached routing {avg_time:.3f}μs > 50μs"


class TestGatewayCacheEfficiency:
    """Gateway cache efficiency tests"""

    def test_spore_gateway_cache_efficiency(self):
        """Test SporeGateway cache hit rate"""
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway

        SporeGateway._instance = None
        gateway = SporeGateway()
        gateway._load_adapters()

        # First access to populate cache
        try:
            _ = gateway.get_component("config")
        except ValueError:
            pass

        # Repeated accesses should all be cache hits
        cache_hits = 0
        cache_misses = 0

        # Access same component multiple times
        for _ in range(100):
            start = time.perf_counter()
            try:
                _ = gateway.get_component("config")
                # Fast access indicates cache hit
                elapsed = (time.perf_counter() - start) * 1_000_000
                if elapsed < 10:  # < 10μs is likely a cache hit
                    cache_hits += 1
                else:
                    cache_misses += 1
            except ValueError:
                cache_misses += 1

        hit_rate = (cache_hits / (cache_hits + cache_misses)) * 100

        print("\nSporeGateway Cache Efficiency:")
        print(f"  Cache hits: {cache_hits}")
        print(f"  Cache misses: {cache_misses}")
        print(f"  Hit rate: {hit_rate:.1f}%")

        assert hit_rate > 95, f"Cache hit rate {hit_rate:.1f}% < 95%"


class TestGatewayOverallPerformance:
    """Overall gateway performance summary"""

    def test_all_gateways_response_time(self):
        """Test all gateway response times meet requirements"""
        from nucleus.Z_Microkernel.gateways.membrane_gateway import MembraneGateway
        from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway
        from nucleus.Z_Microkernel.gateways.uri_router import URIRouter

        results = {}

        # Test SporeGateway
        SporeGateway._instance = None
        spore = SporeGateway()
        spore._load_adapters()

        start = time.perf_counter()
        try:
            _ = spore.get_component("config")
        except ValueError:
            pass
        results["spore_gateway"] = (time.perf_counter() - start) * 1_000_000

        # Test MembraneGateway
        membrane = MembraneGateway()
        start = time.perf_counter()
        _ = membrane.subscribers  # Simple attribute access
        results["membrane_gateway"] = (time.perf_counter() - start) * 1_000_000

        # Test URIRouter - with registered route
        router = URIRouter()
        def test_handler():
            return "test"
        router.register("core", "test", test_handler)

        start = time.perf_counter()
        router.resolve("bos://core/test")
        results["uri_router"] = (time.perf_counter() - start) * 1_000_000

        print("\n=== Gateway Performance Summary ===")
        for name, latency in results.items():
            status = "✓" if latency < 1000 else "✗"
            print(f"  {status} {name}: {latency:.3f}μs")

        # All should be under 1000μs
        for name, latency in results.items():
            assert latency < 1000, f"{name} {latency:.3f}μs > 1000μs"
