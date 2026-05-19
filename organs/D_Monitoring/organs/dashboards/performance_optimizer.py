from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Performance optimization for Dashboard 2.0 (< 2s load time)
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Performance Optimizer ≡ Module
# 内涵 ≝ {Performance, Optimizer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PerformanceOptimizer)}
# 功能 ⊢ {Performance_Optimizer, Init_Performance, Validate_Optimizer}
# =============================================================================



import asyncio
import gzip
import hashlib
import logging
import time
from collections.abc import Callable
from functools import wraps
from typing import Any

logger = logging.getLogger(__name__)


class PerformanceOptimizer:
    """Performance optimization utilities for Dashboard 2.0.

    Optimizations:
    1. Response caching with TTL
    2. Gzip compression for large responses
    3. Lazy loading for expensive operations
    4. Connection pooling for metrics collection
    5. Metric aggregation and sampling
    """

    def __init__(self) -> None:
        self._cache: dict[str, tuple[Any, float]] = {}
        self._cache_ttl = 5.0  # 5 second default TTL
        self._compression_threshold = 1024  # Compress responses > 1KB

    def cached(self, ttl: float | None = None) -> Callable:
        """Decorator for caching function results."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def async_wrapper(*args: object, **kwargs: object) -> object:
                key = self._cache_key(func, args, kwargs)
                cached = self._get_cached(key)
                if cached is not None:
                    return cached

                result = await func(*args, **kwargs)
                self._set_cached(key, result, ttl or self._cache_ttl)
                return result

            @wraps(func)
            def sync_wrapper(*args: object, **kwargs: object) -> object:
                key = self._cache_key(func, args, kwargs)
                cached = self._get_cached(key)
                if cached is not None:
                    return cached

                result = func(*args, **kwargs)
                self._set_cached(key, result, ttl or self._cache_ttl)
                return result

            import inspect
            if inspect.iscoroutinefunction(func):
                return async_wrapper
            return sync_wrapper
        return decorator

    def compress_response(self, data: str | bytes) -> tuple[bytes, bool]:
        """Compress response data if above threshold."""
        if isinstance(data, str):
            data = data.encode('utf-8')

        if len(data) < self._compression_threshold:
            return data, False

        compressed = gzip.compress(data, compresslevel=6)
        return compressed, True

    def optimize_metrics_data(
        self,
        metrics: dict[str, list],
        max_points: int = 100,
        sampling_mode: str = "adaptive"
    ) -> dict[str, list]:
        """Optimize metric data size through downsampling.

        Sampling modes:
        - adaptive: Keep recent data dense, older data sparse
        - uniform: Uniform sampling across all points
        - latest: Only keep latest N points
        """
        optimized = {}

        for path, points in metrics.items():
            if len(points) <= max_points:
                optimized[path] = points
                continue

            if sampling_mode == "latest":
                optimized[path] = points[-max_points:]
            elif sampling_mode == "uniform":
                step = len(points) // max_points
                optimized[path] = points[::step][:max_points]
            else:  # adaptive
                # Keep last 20 points in full detail
                recent = points[-20:]
                # Sample older points
                older = points[:-20]
                if older:
                    step = max(1, len(older) // (max_points - 20))
                    sampled_older = older[::step]
                    optimized[path] = sampled_older + recent
                else:
                    optimized[path] = recent

        return optimized

    def parallel_collect(
        self,
        collectors: list[tuple[str, Callable]],
        timeout: float = 2.0
    ) -> dict[str, Any]:
        """Execute collectors in parallel with timeout."""
        results = {}

        async def collect_with_timeout(name: str, collector: Callable) -> object | None:
            try:
                import inspect
                if inspect.iscoroutinefunction(collector):
                    return await asyncio.wait_for(collector(), timeout=timeout)
                else:
                    return collector()
            except TimeoutError:
                logger.warning("[Performance] Collector %s timed out", name)
                return None
            except (ValueError, TypeError, RuntimeError) as e:
                logger.error("[Performance] Collector %s error: %s", name, str(e))
                return None

        async def run_all() -> None:
            tasks = [
                asyncio.create_task(collect_with_timeout(name, collector))
                for name, collector in collectors
            ]
            completed = await asyncio.gather(*tasks, return_exceptions=True)

            for (name, _), result in zip(collectors, completed, strict=False):
                if not isinstance(result, Exception):
                    results[name] = result

        try:
            asyncio.run(run_all())
        except (RuntimeError, ValueError) as e:
            logger.error("[Performance] Parallel collection failed: %s", str(e))

        return results

    def batch_operations(self, operations: list[Callable], batch_size: int = 10) -> list[Any]:
        """Execute operations in batches to control memory/CPU."""
        results = []

        for i in range(0, len(operations), batch_size):
            batch = operations[i:i + batch_size]
            batch_results = [op() for op in batch]
            results.extend(batch_results)

        return results

    def measure_performance(self, name: str) -> Callable:
        """Decorator to measure function execution time."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def async_wrapper(*args: object, **kwargs: object) -> object:
                start = time.perf_counter()
                try:
                    return await func(*args, **kwargs)
                finally:
                    elapsed = (time.perf_counter() - start) * 1000
                    logger.debug("[Performance] %s took %.2fms", name, elapsed)

            @wraps(func)
            def sync_wrapper(*args: object, **kwargs: object) -> object:
                start = time.perf_counter()
                try:
                    return func(*args, **kwargs)
                finally:
                    elapsed = (time.perf_counter() - start) * 1000
                    logger.debug("[Performance] %s took %.2fms", name, elapsed)

            import inspect
            if inspect.iscoroutinefunction(func):
                return async_wrapper
            return sync_wrapper
        return decorator

    def _cache_key(self, func: Callable, args: tuple, kwargs: dict) -> str:
        """Generate cache key from function and arguments."""
        key_data = f"{func.__module__}.{func.__name__}:{args}:{sorted(kwargs.items())}"
        return hashlib.md5(key_data.encode()).hexdigest()

    def _get_cached(self, key: str) -> object | None:
        """Get cached value if not expired."""
        if key not in self._cache:
            return None

        value, expiry = self._cache[key]
        if time.time() > expiry:
            del self._cache[key]
            return None

        return value

    def _set_cached(self, key: str, value: object, ttl: float) -> None:
        """Set cached value with TTL."""
        self._cache[key] = (value, time.time() + ttl)

    def clear_cache(self) -> None:
        """Clear all cached data."""
        self._cache.clear()
        logger.info("[Performance] Cache cleared")

    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        total_entries = len(self._cache)
        expired = sum(1 for _, expiry in self._cache.values() if time.time() > expiry)

        return {
            "total_entries": total_entries,
            "expired_entries": expired,
            "active_entries": total_entries - expired
        }


class LazyLoader:
    """Lazy loading for expensive dashboard components."""

    def __init__(self) -> None:
        self._loaded: dict[str, Any] = {}
        self._loaders: dict[str, Callable] = {}
        self._load_times: dict[str, float] = {}

    def register(self, name: str, loader: Callable) -> None:
        """Register a lazy loader."""
        self._loaders[name] = loader

    def get(self, name: str) -> object:
        """Get component, loading if necessary."""
        if name in self._loaded:
            return self._loaded[name]

        if name not in self._loaders:
            raise KeyError(f"No loader registered for: {name}")

        start = time.perf_counter()
        self._loaded[name] = self._loaders[name]()
        self._load_times[name] = (time.perf_counter() - start) * 1000

        logger.debug("[LazyLoader] Loaded %s in %.2fms", name, self._load_times[name])
        return self._loaded[name]

    def is_loaded(self, name: str) -> bool:
        """Check if component is loaded."""
        return name in self._loaded

    def preload(self, names: list[str]) -> None:
        """Preload multiple components."""
        for name in names:
            try:
                self.get(name)
            except (KeyError, ImportError, AttributeError) as e:
                logger.error("[LazyLoader] Failed to preload %s: %s", name, str(e))

    def get_stats(self) -> dict[str, Any]:
        """Get loading statistics."""
        return {
            "registered": list(self._loaders.keys()),
            "loaded": list(self._loaded.keys()),
            "load_times_ms": self._load_times
        }


class ConnectionPool:
    """Connection pool for metrics collection."""

    def __init__(self, max_size: int = 10, max_idle: float = 60.0) -> None:
        self._max_size = max_size
        self._max_idle = max_idle
        self._pool: dict[str, tuple[Any, float]] = {}  # conn -> last_used
        self._factory: dict[str, Callable] = {}
        self._cleanup_task: asyncio.Task | None = None

    def register_factory(self, name: str, factory: Callable) -> None:
        """Register connection factory."""
        self._factory[name] = factory

    async def get(self, name: str) -> object:
        """Get connection from pool or create new."""
        # Return existing available connection
        now = time.time()
        for conn, last_used in list(self._pool.items()):
            if now - last_used > self._max_idle:
                await self._close(conn)
                del self._pool[conn]

        if len(self._pool) < self._max_size and name in self._factory:
            conn = self._factory[name]()
            self._pool[conn] = now
            return conn

        raise RuntimeError(f"Connection pool exhausted for: {name}")

    async def release(self, conn: object) -> None:
        """Release connection back to pool."""
        if conn in self._pool:
            self._pool[conn] = time.time()

    async def _close(self, conn: object) -> None:
        """Close a connection."""
        if hasattr(conn, 'close'):
            if asyncio.iscoroutinefunction(conn.close):
                await conn.close()
            else:
                conn.close()

    async def cleanup(self) -> None:
        """Cleanup idle connections."""
        now = time.time()
        to_close = [
            conn for conn, last_used in self._pool.items()
            if now - last_used > self._max_idle
        ]
        for conn in to_close:
            await self._close(conn)
            del self._pool[conn]

    async def close_all(self) -> None:
        """Close all connections."""
        for conn in list(self._pool.keys()):
            await self._close(conn)
        self._pool.clear()


def optimize_dashboard_for_fast_load() -> dict[str, Any]:
    """Apply all optimizations for < 2s dashboard load time.

    Returns optimization configuration.
    """
    config = {
        "cache_enabled": True,
        "cache_ttl_seconds": 5,
        "compression_enabled": True,
        "compression_threshold_bytes": 1024,
        "metric_sampling": {
            "enabled": True,
            "max_points": 100,
            "mode": "adaptive"
        },
        "lazy_loading": {
            "enabled": True,
            "preload": ["metrics", "alerts"],
            "defer": ["historical_data", "snapshots"]
        },
        "connection_pool": {
            "enabled": True,
            "max_size": 10,
            "max_idle_seconds": 60
        },
        "parallel_collection": {
            "enabled": True,
            "timeout_seconds": 2.0
        }
    }

    logger.info("[Performance] Dashboard optimization config applied")
    return config
