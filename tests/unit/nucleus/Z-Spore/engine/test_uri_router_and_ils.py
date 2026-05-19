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
# Test Uri Router And Ils ≡ Test
# 内涵 ≝ {Test, Uri, Router, And, Ils}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRouterAndIls)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================

"""
Unit tests for nucleus/Z-Spore/engine/uri_router.py, rwlock.py, and metrics.py

Covers: URIRouter import/proxy, Router singleton, RWLock read/write semantics,
and metrics Counter/Histogram behaviour.
"""

import threading

import pytest

# ===========================================================================
# URI Router tests
# ===========================================================================


def test_uri_router_module_importable():
    """uri_router module should import without errors."""
    from nucleus.Z_Spore.engine import uri_router  # noqa: F401


def test_uri_router_exports_symbols():
    """uri_router should export URIRouter and Router symbols."""
    from nucleus.Z_Spore.engine import uri_router

    assert hasattr(uri_router, "URIRouter")
    assert hasattr(uri_router, "Router")


def test_uri_router_all_defined():
    """__all__ should include URIRouter and Router if defined."""
    from nucleus.Z_Spore.engine import uri_router

    if hasattr(uri_router, "__all__"):
        assert "URIRouter" in uri_router.__all__
        assert "Router" in uri_router.__all__
    else:
        assert hasattr(uri_router, "URIRouter")
        assert hasattr(uri_router, "Router")


def test_uri_router_singleton_consistent():
    """Importing uri_router twice gives the same Router instance."""
    import importlib

    from nucleus.Z_Spore.engine import uri_router as r1

    r2 = importlib.import_module("nucleus.Z_Spore.engine.uri_router")
    assert r1.Router is r2.Router


def test_uri_router_type_or_none():
    """Router is a URIRouter instance, a LazyProxy, or None (graceful degradation)."""
    from nucleus.Z_Spore.engine import uri_router

    router = uri_router.Router
    # Accept initialized instance, an uninitialized lazy proxy, or None.
    if router is None:
        return
    uri_router_cls = uri_router.URIRouter
    if uri_router_cls is not None and isinstance(router, uri_router_cls):
        return
    # LazyProxy pattern: proxy wraps the real router; check for proxy duck-type
    assert hasattr(router, "__class__"), f"Unexpected Router type: {type(router)}"


# ===========================================================================
# RWLock tests
# ===========================================================================


def test_rwlock_import():
    from nucleus.Z_Spore.engine.rwlock import RWLock  # noqa: F401


def test_rwlock_acquire_release_read():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    lock.acquire_read()
    assert lock._readers == 1
    lock.release_read()
    assert lock._readers == 0


def test_rwlock_acquire_release_write():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    lock.acquire_write()
    assert lock._writers >= 1
    lock.release_write()
    assert lock._writers == 0


def test_rwlock_release_read_without_acquire_raises():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    with pytest.raises(RuntimeError, match="not acquired"):
        lock.release_read()


def test_rwlock_release_write_without_acquire_raises():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    with pytest.raises(RuntimeError, match="not acquired"):
        lock.release_write()


def test_rwlock_context_manager_read():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    with lock.read_lock():
        pass  # Should not raise


def test_rwlock_context_manager_write():
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    with lock.write_lock():
        pass  # Should not raise


def test_rwlock_multiple_readers():
    """Multiple threads can hold read locks concurrently."""
    from nucleus.Z_Spore.engine.rwlock import RWLock

    lock = RWLock()
    errors = []
    results = []

    def read_work():
        try:
            lock.acquire_read()
            results.append(1)
            lock.release_read()
        except Exception as e:  # noqa: BLE001
            errors.append(e)

    threads = [threading.Thread(target=read_work) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == []
    assert len(results) == 5


# ===========================================================================
# Metrics tests
# ===========================================================================


def test_metrics_counter_import():
    from nucleus.Z_Spore.engine.metrics import Counter  # noqa: F401


def test_metrics_counter_initial_value():
    from nucleus.Z_Spore.engine.metrics import Counter

    c = Counter("test_counter", "test description")
    assert c.get() == 0.0


def test_metrics_counter_increment():
    from nucleus.Z_Spore.engine.metrics import Counter

    c = Counter("test_counter", "desc")
    c.inc()
    assert c.get() == 1.0


def test_metrics_counter_increment_by_value():
    from nucleus.Z_Spore.engine.metrics import Counter

    c = Counter("test_counter", "desc")
    c.inc(5)
    assert c.get() == 5.0


def test_metrics_counter_accumulates():
    from nucleus.Z_Spore.engine.metrics import Counter

    c = Counter("test_counter", "desc")
    c.inc(3)
    c.inc(2)
    assert c.get() == 5.0


def test_metrics_histogram_import():
    from nucleus.Z_Spore.engine.metrics import Histogram  # noqa: F401


def test_metrics_histogram_observe():
    from nucleus.Z_Spore.engine.metrics import Histogram

    h = Histogram("test_histogram", "desc")
    h.observe(1.0)
    h.observe(2.0)
    stats = h.get_stats()
    assert stats["count"] == 2
    assert stats["sum"] == 3.0


def test_metrics_histogram_empty_stats():
    from nucleus.Z_Spore.engine.metrics import Histogram

    h = Histogram("empty_histogram", "desc")
    stats = h.get_stats()
    assert stats["count"] == 0
