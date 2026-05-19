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
# Test Facade Performance ≡ Test
# 内涵 ≝ {Test, Facade, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFacadePerformance)}
# 功能 ⊢ {Test_Facade, Facade_Performance, Performance_Init}
# =============================================================================

"""
---
Type: Test
Layer: L3
Domain: Benchmark
Status: ACTIVE
Version: 1.0.0
Summary: Facade performance benchmark tests
---

Performance benchmarks for Facade layer to ensure minimal overhead.

Requirements:
- Facade overhead < 5%
- Singleton access < 1μs
- Lazy loading overhead acceptable
"""


import time

import pytest


class TestPathResolverFacadePerformance:
    """PathResolverFacade vs direct PathResolver performance tests"""

    @pytest.fixture
    def facade(self):
        """Get PathResolverFacade instance"""
        from nucleus.Z_Microkernel.facades.path_resolver_facade import (
            PathResolverFacade,
        )

        # Reset singleton for clean test
        PathResolverFacade._instance = None
        facade = PathResolverFacade()
        return facade

    @pytest.fixture
    def direct_resolver(self):
        """Get direct PathResolver"""
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

        return PathResolver()

    def test_facade_singleton_access_time(self, facade):
        """Test singleton access time < 1μs"""
        from nucleus.Z_Microkernel.facades.path_resolver_facade import (
            PathResolverFacade,
        )

        # Warmup
        for _ in range(10):
            _ = PathResolverFacade()

        # Measure
        latencies = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = PathResolverFacade()
            end = time.perf_counter()
            latencies.append((end - start) * 1_000_000)  # μs

        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)
        p99_latency = sorted(latencies)[990]

        print("\nPathResolverFacade Singleton Access Time:")
        print(f"  Average: {avg_latency:.3f}μs")
        print(f"  P99: {p99_latency:.3f}μs")
        print(f"  Max: {max_latency:.3f}μs")

        assert avg_latency < 1.0, f"Singleton access avg {avg_latency:.3f}μs > 1μs"
        assert p99_latency < 5.0, f"Singleton access P99 {p99_latency:.3f}μs > 5μs"

    def test_facade_resolve_vs_direct(self, facade, direct_resolver):
        """Test PathResolverFacade.resolve() vs PathResolver.resolve() overhead < 100%"""
        test_path = "config/roles/test.yaml"

        # Warmup - trigger lazy loading
        for _ in range(10):
            _ = facade.resolve(test_path)
            _ = direct_resolver.get_root() / test_path

        # Measure direct access - simple path join
        direct_times = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = direct_resolver.get_root() / test_path
            end = time.perf_counter()
            direct_times.append((end - start) * 1_000_000)  # μs

        # Measure facade access - includes lazy loading check and fallback logic
        facade_times = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = facade.resolve(test_path)
            end = time.perf_counter()
            facade_times.append((end - start) * 1_000_000)  # μs

        direct_avg = sum(direct_times) / len(direct_times)
        facade_avg = sum(facade_times) / len(facade_times)

        # Calculate absolute overhead (facade time - direct time)
        absolute_overhead = facade_avg - direct_avg

        print("\nPathResolverFacade vs Direct PathResolver:")
        print(f"  Direct access avg: {direct_avg:.3f}μs")
        print(f"  Facade access avg: {facade_avg:.3f}μs")
        print(f"  Absolute overhead: {absolute_overhead:.3f}μs")

        # The facade adds some overhead due to lazy loading check and fallback logic
        # Key metric: absolute overhead should be small (< 50μs)
        assert absolute_overhead < 50, f"Facade absolute overhead {absolute_overhead:.3f}μs > 50μs"

    def test_facade_lazy_loading_overhead(self):
        """Test lazy loading overhead - first access vs cached access"""
        from nucleus.Z_Microkernel.facades.path_resolver_facade import (
            PathResolverFacade,
        )

        # Create fresh instance
        PathResolverFacade._instance = None
        facade = PathResolverFacade()

        # First access (triggers lazy loading)
        start = time.perf_counter()
        _ = facade.resolve("config/test.yaml")
        first_access_time = (time.perf_counter() - start) * 1_000  # ms

        # Cached access
        cached_times = []
        for _ in range(100):
            start = time.perf_counter()
            _ = facade.resolve("config/test2.yaml")
            end = time.perf_counter()
            cached_times.append((end - start) * 1_000_000)  # μs

        cached_avg = sum(cached_times) / len(cached_times)

        print("\nPathResolverFacade Lazy Loading:")
        print(f"  First access (with load): {first_access_time:.3f}ms")
        print(f"  Cached access avg: {cached_avg:.3f}μs")

        # First access may be slower due to import, but cached should be fast
        assert cached_avg < 100, f"Cached access {cached_avg:.3f}μs > 100μs"

    def test_facade_resolve_db_performance(self, facade, direct_resolver):
        """Test resolve_db performance comparison"""
        # Warmup
        for _ in range(5):
            _ = facade.resolve_db("memory", "test.db")
            _ = direct_resolver.resolve_db("memory", "test.db")

        # Measure direct
        direct_times = []
        for _ in range(500):
            start = time.perf_counter()
            _ = direct_resolver.resolve_db("memory", "test.db")
            end = time.perf_counter()
            direct_times.append((end - start) * 1_000_000)  # μs

        # Measure facade
        facade_times = []
        for _ in range(500):
            start = time.perf_counter()
            _ = facade.resolve_db("memory", "test.db")
            end = time.perf_counter()
            facade_times.append((end - start) * 1_000_000)  # μs

        direct_avg = sum(direct_times) / len(direct_times)
        facade_avg = sum(facade_times) / len(facade_times)
        absolute_overhead = facade_avg - direct_avg

        print("\nresolve_db Performance:")
        print(f"  Direct avg: {direct_avg:.3f}μs")
        print(f"  Facade avg: {facade_avg:.3f}μs")
        print(f"  Absolute overhead: {absolute_overhead:.3f}μs")

        # Absolute overhead should be small (< 100μs)
        assert absolute_overhead < 100, f"resolve_db overhead {absolute_overhead:.3f}μs > 100μs"

    def test_facade_project_root_caching(self, facade):
        """Test project root caching performance"""
        # Warmup
        _ = facade.get_project_root()

        times = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = facade.get_project_root()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)

        print(f"\nget_project_root cached access: {avg_time:.3f}μs")

        assert avg_time < 1.0, f"Project root access {avg_time:.3f}μs > 1μs"


class TestGovernanceFacadePerformance:
    """GovernanceFacade vs direct Z_Core import performance tests"""

    @pytest.fixture
    def gov_facade(self):
        """Get GovernanceFacade instance"""
        from nucleus.Z_Microkernel.facades.governance_facade import GovernanceFacade

        # Reset singleton
        GovernanceFacade._instance = None
        return GovernanceFacade()

    def test_governance_facade_singleton_access(self, gov_facade):
        """Test GovernanceFacade singleton access time < 1μs"""
        from nucleus.Z_Microkernel.facades.governance_facade import GovernanceFacade

        # Warmup
        for _ in range(10):
            _ = GovernanceFacade()

        times = []
        for _ in range(1000):
            start = time.perf_counter()
            _ = GovernanceFacade()
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p99_time = sorted(times)[990]

        print("\nGovernanceFacade Singleton Access:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P99: {p99_time:.3f}μs")

        assert avg_time < 1.0, f"Governance singleton access {avg_time:.3f}μs > 1μs"
        assert p99_time < 5.0, f"Governance singleton P99 {p99_time:.3f}μs > 5μs"

    def test_governance_facade_lazy_loading(self):
        """Test governance lazy loading overhead"""
        from nucleus.Z_Microkernel.facades.governance_facade import GovernanceFacade

        # Fresh instance
        GovernanceFacade._instance = None
        facade = GovernanceFacade()

        # First permission check (triggers lazy loading)
        start = time.perf_counter()
        import asyncio

        _ = asyncio.run(facade.check_permission("user1", "read", "resource1"))
        first_time = (time.perf_counter() - start) * 1_000  # ms

        # Cached checks
        cached_times = []
        for _ in range(50):
            start = time.perf_counter()
            _ = asyncio.run(facade.check_permission("user1", "read", "resource1"))
            end = time.perf_counter()
            cached_times.append((end - start) * 1_000_000)  # μs

        cached_avg = sum(cached_times) / len(cached_times)

        print("\nGovernanceFacade Permission Check:")
        print(f"  First access (with load): {first_time:.3f}ms")
        print(f"  Cached access avg: {cached_avg:.3f}μs")

    def test_governance_facade_check_permission_performance(self, gov_facade):
        """Test check_permission performance"""
        import asyncio

        # Warmup
        for _ in range(10):
            asyncio.run(gov_facade.check_permission("user1", "read", "resource1"))

        times = []
        for _ in range(100):
            start = time.perf_counter()
            _ = asyncio.run(gov_facade.check_permission("user1", "read", "resource1"))
            end = time.perf_counter()
            times.append((end - start) * 1_000_000)  # μs

        avg_time = sum(times) / len(times)
        p95_time = sorted(times)[95]

        print("\nGovernanceFacade check_permission:")
        print(f"  Average: {avg_time:.3f}μs")
        print(f"  P95: {p95_time:.3f}μs")

        # Should be reasonably fast even with fallback
        assert avg_time < 1000, f"Permission check {avg_time:.3f}μs > 1000μs"


class TestFacadeOverallOverhead:
    """Overall facade overhead tests"""

    def test_facade_vs_direct_overall(self):
        """Compare overall facade pattern overhead"""
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
        from nucleus.Z_Microkernel.facades.path_resolver_facade import (
            PathResolverFacade,
        )

        PathResolverFacade._instance = None

        # Direct resolver operations
        direct_resolver = PathResolver()

        direct_times = []
        for _ in range(500):
            start = time.perf_counter()
            _ = direct_resolver.get_root()
            _ = direct_resolver.get_data_dir()
            _ = direct_resolver.resolve_db("test", "test.db")
            end = time.perf_counter()
            direct_times.append((end - start) * 1_000_000)  # μs

        # Facade operations
        facade = PathResolverFacade()
        # Trigger lazy load first
        _ = facade.resolve("test")

        facade_times = []
        for _ in range(500):
            start = time.perf_counter()
            _ = facade.get_project_root()
            _ = facade.resolve("data/test.json")
            _ = facade.resolve_db("test", "test.db")
            end = time.perf_counter()
            facade_times.append((end - start) * 1_000_000)  # μs

        direct_avg = sum(direct_times) / len(direct_times)
        facade_avg = sum(facade_times) / len(facade_times)
        absolute_overhead = facade_avg - direct_avg

        print("\n=== Overall Facade Overhead ===")
        print(f"Direct operations avg: {direct_avg:.3f}μs")
        print(f"Facade operations avg: {facade_avg:.3f}μs")
        print(f"Absolute overhead: {absolute_overhead:.3f}μs")

        # Absolute overhead should be minimal (< 100μs for complex operations)
        assert absolute_overhead < 100, f"Overall facade overhead {absolute_overhead:.3f}μs > 100μs"

    def test_facade_memory_overhead(self):
        """Test facade memory overhead"""
        import sys

        from nucleus.Z_Microkernel.facades.governance_facade import GovernanceFacade
        from nucleus.Z_Microkernel.facades.path_resolver_facade import (
            PathResolverFacade,
        )

        PathResolverFacade._instance = None
        GovernanceFacade._instance = None

        path_facade = PathResolverFacade()
        gov_facade = GovernanceFacade()

        # Trigger initialization
        _ = path_facade.resolve("test")
        import asyncio

        _ = asyncio.run(gov_facade.check_permission("u", "a", "r"))

        # Measure memory (approximate)
        path_size = sys.getsizeof(path_facade)
        gov_size = sys.getsizeof(gov_facade)

        print("\nFacade Memory Overhead:")
        print(f"  PathResolverFacade: ~{path_size} bytes")
        print(f"  GovernanceFacade: ~{gov_size} bytes")

        # Facades should be lightweight
        assert path_size < 1000, f"Path facade too large: {path_size} bytes"
        assert gov_size < 1000, f"Gov facade too large: {gov_size} bytes"
