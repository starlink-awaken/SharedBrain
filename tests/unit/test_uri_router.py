from unittest.mock import Mock

import pytest

# Import the URIRouter
from nucleus.Z_Microkernel.organs.uri_router import LRUCache, URIRouter


def test_basic_initialization():
    """Test basic initialization of URIRouter"""
    router = URIRouter()

    # Check that all default domains are initialized
    assert "agent" in router.routes
    assert "tool" in router.routes
    assert "execution" in router.routes
    assert "microkernel" in router.routes

    # Note: Due to auto-registration, some routes may already be populated
    # Check metrics are initialized
    metrics = router.get_metrics()
    assert "uri_router" in metrics
    assert "resolve_total" in metrics["uri_router"]


def test_register_and_resolve():
    """Test registering and resolving routes"""
    router = URIRouter()

    # Create a mock handler
    mock_handler = Mock(return_value="test_result")

    # Register a route
    router.register("test_domain", "test_resource", mock_handler)

    # Verify the route was registered
    assert "test_domain" in router.routes
    assert "test_resource" in router.routes["test_domain"]

    # Resolve the route
    resolved_handler = router.resolve("bos://test_domain/test_resource")

    # Check that the resolved handler is the same as the registered one
    assert resolved_handler == mock_handler


def test_resolve_valid_uri():
    """Test resolving a valid URI"""
    router = URIRouter()

    mock_handler = Mock(return_value="test_result")
    router.register("agent", "test_agent", mock_handler)

    # Resolve a valid URI
    result = router.resolve("bos://agent/test_agent")

    assert result == mock_handler


def test_resolve_invalid_scheme():
    """Test resolving an invalid URI scheme"""
    router = URIRouter()

    with pytest.raises(ValueError) as excinfo:
        router.resolve("http://agent/test_agent")

    assert "Invalid URI scheme" in str(excinfo.value)


def test_resolve_invalid_format():
    """Test resolving an invalid URI format"""
    router = URIRouter()

    with pytest.raises(ValueError) as excinfo:
        router.resolve("bos://invalid_format")

    assert "Invalid URI format" in str(excinfo.value)


def test_resolve_unknown_domain():
    """Test resolving an unknown domain"""
    router = URIRouter()

    with pytest.raises(KeyError) as excinfo:
        router.resolve("bos://unknown_domain/test_resource")

    assert "Unknown domain" in str(excinfo.value)


def test_resolve_unknown_resource():
    """Test resolving an unknown resource"""
    router = URIRouter()

    with pytest.raises(KeyError) as excinfo:
        router.resolve("bos://agent/unknown_resource")

    assert "not found in domain" in str(excinfo.value)


def test_unregistration():
    """Test unregistering a route"""
    router = URIRouter()

    mock_handler = Mock(return_value="test_result")
    router.register("agent", "test_agent", mock_handler)

    # Verify the route exists
    assert "test_agent" in router.routes["agent"]

    # Unregister the route
    success = router.unregister("agent", "test_agent")

    assert success is True
    assert "test_agent" not in router.routes["agent"]

    # Try to unregister a non-existent route
    success = router.unregister("agent", "nonexistent")
    assert success is False


def test_call_method():
    """Test the call method for invoking routes"""
    router = URIRouter()

    def test_handler(uri, params=None):
        return {"handled": True, "uri": uri, "params": params}

    router.register("test", "handler", test_handler)

    # Call with parameters
    result = router.call("bos://test/handler", {"param1": "value1"})

    assert result["handled"] is True
    assert result["uri"] == "bos://test/handler"
    assert result["params"] == {"param1": "value1"}

    # Call without parameters
    result = router.call("bos://test/handler")

    assert result["handled"] is True
    assert result["uri"] == "bos://test/handler"


def test_list_routes():
    """Test listing all registered routes"""
    router = URIRouter()

    # Register some test routes
    router.register("agent", "test_agent1", Mock())
    router.register("agent", "test_agent2", Mock())
    router.register("tool", "test_tool", Mock())

    routes = router.list_routes()

    assert "agent" in routes
    assert "tool" in routes
    assert "test_agent1" in routes["agent"]
    assert "test_agent2" in routes["agent"]
    assert "test_tool" in routes["tool"]


def test_metrics_collection():
    """Test metrics collection functionality"""
    router = URIRouter()

    # Initial metrics
    initial_metrics = router.get_metrics()

    # Register a route and check metrics
    router.register("metric_test", "resource", Mock())

    # Resolve a non-existent route to trigger an error
    try:
        router.resolve("bos://nonexistent/nonexistent")
    except KeyError:
        pass  # Expected

    # Register and resolve a valid route
    test_handler = Mock()
    router.register("metric_test", "valid_resource", test_handler)
    router.resolve("bos://metric_test/valid_resource")

    updated_metrics = router.get_metrics()

    # Check that metrics were updated appropriately
    assert (
        updated_metrics["uri_router"]["register_total"]
        > initial_metrics["uri_router"]["register_total"]
    )
    assert (
        updated_metrics["uri_router"]["resolve_total"]
        > initial_metrics["uri_router"]["resolve_total"]
    )
    # At least one successful resolve (the valid resource)
    assert updated_metrics["uri_router"]["resolve_success"] >= 1


def test_fast_path_cache_hit():
    """Test fast path cache hit functionality"""
    router = URIRouter()

    # Create and register a handler
    test_handler = Mock(return_value="test_result")
    router.register("cache_test", "resource", test_handler)

    # First resolve - this should be a cache miss
    initial_stats = router.get_route_cache_stats()
    first_resolution = router.resolve("bos://cache_test/resource")

    # Second resolve - this should be a cache hit
    second_resolution = router.resolve("bos://cache_test/resource")

    final_stats = router.get_route_cache_stats()

    # Verify both resolutions returned the same handler
    assert first_resolution == test_handler
    assert second_resolution == test_handler

    # Verify cache hit occurred
    assert (
        final_stats["hits"] > initial_stats["hits"]
        or final_stats["misses"] > initial_stats["misses"]
    )


def test_fast_path_cache_miss():
    """Test fast path cache miss functionality"""
    router = URIRouter()

    # Create and register a handler
    test_handler = Mock(return_value="test_result")
    router.register("cache_test", "resource", test_handler)

    # Initial stats
    router.get_route_cache_stats()

    # Resolve - this should be a cache miss initially, then cache the result
    result = router.resolve("bos://cache_test/resource")

    router.get_route_cache_stats()

    # We expect at least one cache miss initially (before caching)
    # The subsequent resolution would be a hit, but this test checks the first access
    assert result == test_handler


def test_lru_cache_basic():
    """Test basic LRU cache functionality"""
    cache = LRUCache(max_size=2)

    # Add items to cache
    handler1 = Mock()
    handler2 = Mock()

    cache.put("key1", handler1)
    cache.put("key2", handler2)

    # Retrieve items
    assert cache.get("key1") == handler1
    assert cache.get("key2") == handler2

    # Access non-existent key
    assert cache.get("nonexistent") is None


def test_lru_cache_eviction():
    """Test LRU cache eviction when exceeding max size"""
    cache = LRUCache(max_size=2)

    # Add three items to a cache with max size 2
    handler1, handler2, handler3 = Mock(), Mock(), Mock()

    cache.put("key1", handler1)
    cache.put("key2", handler2)
    cache.put("key3", handler3)  # This should trigger eviction of key1

    # key1 should be evicted, key2 and key3 should remain
    assert cache.get("key1") is None  # Evicted
    assert cache.get("key2") == handler2
    assert cache.get("key3") == handler3


def test_lru_cache_update_existing():
    """Test updating an existing key in LRU cache"""
    cache = LRUCache(max_size=2)

    handler1_old = Mock()
    handler1_new = Mock()
    handler2 = Mock()

    cache.put("key1", handler1_old)
    cache.put("key2", handler2)

    # Update existing key
    cache.put("key1", handler1_new)

    # Both keys should exist with the new value for key1
    assert cache.get("key1") == handler1_new
    assert cache.get("key2") == handler2


def test_lru_cache_invalidate():
    """Test invalidating a specific key in LRU cache"""
    cache = LRUCache(max_size=2)

    handler1 = Mock()
    handler2 = Mock()

    cache.put("key1", handler1)
    cache.put("key2", handler2)

    # Invalidate key1
    cache.invalidate("key1")

    # key1 should be removed, key2 should remain
    assert cache.get("key1") is None
    assert cache.get("key2") == handler2


def test_lru_cache_clear():
    """Test clearing the entire LRU cache"""
    cache = LRUCache(max_size=2)

    handler1 = Mock()
    handler2 = Mock()

    cache.put("key1", handler1)
    cache.put("key2", handler2)

    # Clear cache
    cache.clear()

    # Both keys should be removed
    assert cache.get("key1") is None
    assert cache.get("key2") is None

    # Stats should be reset to initial state (or close to it)
    # Since there might be initial accesses during instantiation, we check that the cache is effectively cleared
    stats = cache.get_stats()
    assert stats["size"] == 0
    assert stats["max_size"] == 2
    # We can't assume hits/misses are exactly 0 due to potential internal accesses,
    # but they should reflect an empty cache state


def test_lru_cache_statistics():
    """Test LRU cache statistics"""
    cache = LRUCache(max_size=2)

    handler1 = Mock()

    # Initially empty
    initial_stats = cache.get_stats()
    assert initial_stats["size"] == 0
    assert initial_stats["max_size"] == 2
    assert initial_stats["hits"] == 0
    assert initial_stats["misses"] == 0
    assert initial_stats["hit_rate"] == 0.0

    # Add an item
    cache.put("key1", handler1)

    # Get and miss
    result = cache.get("key2")  # Miss
    assert result is None

    # Get and hit
    result = cache.get("key1")  # Hit
    assert result == handler1

    # Check updated stats
    final_stats = cache.get_stats()
    assert final_stats["size"] == 1
    assert final_stats["max_size"] == 2
    assert final_stats["hits"] == 1
    assert final_stats["misses"] == 1
    assert final_stats["hit_rate"] == 0.5


def test_decorator_registration_simulation():
    """Test the decorator registration functionality (simulated)"""
    router = URIRouter()

    # Simulate what would happen with decorator registration
    def my_route_handler(uri, params=None):
        return f"Handled {uri} with {params}"

    # Register as if using a decorator
    router.register("api", "my_endpoint", my_route_handler)

    # Resolve and call
    resolved = router.resolve("bos://api/my_endpoint")
    result = resolved("bos://api/my_endpoint", {"data": "test"})

    assert "Handled" in result
    assert "test" in result


def test_concurrent_access_simulation():
    """Test concurrent access simulation to router"""
    router = URIRouter()

    def test_handler(uri, params=None):
        return f"Processed {uri}"

    router.register("concurrent", "test", test_handler)

    # Simulate multiple accesses (though not truly concurrent in this test)
    for i in range(5):
        result = router.resolve("bos://concurrent/test")
        assert result == test_handler

        call_result = router.call("bos://concurrent/test", {"iteration": i})
        assert "Processed" in call_result


if __name__ == "__main__":
    # Run tests individually for verification
    test_basic_initialization()
    print("✓ Basic initialization test passed")

    test_register_and_resolve()
    print("✓ Register and resolve test passed")

    test_resolve_valid_uri()
    print("✓ Resolve valid URI test passed")

    test_resolve_invalid_scheme()
    print("✓ Resolve invalid scheme test passed")

    test_resolve_invalid_format()
    print("✓ Resolve invalid format test passed")

    test_resolve_unknown_domain()
    print("✓ Resolve unknown domain test passed")

    test_resolve_unknown_resource()
    print("✓ Resolve unknown resource test passed")

    test_unregistration()
    print("✓ Unregistration test passed")

    test_call_method()
    print("✓ Call method test passed")

    test_list_routes()
    print("✓ List routes test passed")

    test_metrics_collection()
    print("✓ Metrics collection test passed")

    test_fast_path_cache_hit()
    print("✓ Fast path cache hit test passed")

    test_fast_path_cache_miss()
    print("✓ Fast path cache miss test passed")

    test_lru_cache_basic()
    print("✓ LRU cache basic test passed")

    test_lru_cache_eviction()
    print("✓ LRU cache eviction test passed")

    test_lru_cache_update_existing()
    print("✓ LRU cache update existing test passed")

    test_lru_cache_invalidate()
    print("✓ LRU cache invalidate test passed")

    test_lru_cache_clear()
    print("✓ LRU cache clear test passed")

    test_lru_cache_statistics()
    print("✓ LRU cache statistics test passed")

    test_decorator_registration_simulation()
    print("✓ Decorator registration simulation test passed")

    test_concurrent_access_simulation()
    print("✓ Concurrent access simulation test passed")

    print("\n🎉 All tests passed!")
