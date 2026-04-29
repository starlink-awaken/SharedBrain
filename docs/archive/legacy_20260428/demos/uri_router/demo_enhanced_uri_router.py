#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Enhanced Uri Router ≡ Router
# 内涵 ≝ {Demo, Enhanced, Uri, Router}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoEnhancedUriRouter)}
# 功能 ⊢ {Demo_Enhanced, Enhanced_Uri, Uri_Init}
# =============================================================================

"""Test script to validate the enhanced URIRouter functionality."""

import asyncio
import importlib.util
import logging
import sys
from pathlib import Path

import pytest

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

pytestmark = pytest.mark.skip(
    reason="diagnostic script — run manually for enhanced URIRouter validation"
)

ensure_project_root_on_sys_path()

from nucleus.Z_Microkernel.organs.uri_router import URIRouter
from nucleus.Z_Spore.engine.metrics import get_registry, print_metrics


def dummy_handler(*_args, **_kwargs):
    """Simple test handler"""
    return {"status": "ok", "result": "dummy_handler_called"}


def test_enhanced_features():
    """Test the enhanced features of the URIRouter"""
    print("=" * 80)
    print("Testing Enhanced URIRouter Features")
    print("=" * 80)

    # Clear any existing metrics for a clean test state
    registry = get_registry()
    registry.clear()

    # Create a fresh router instance for testing
    router = URIRouter()

    # Test 1: Verify metrics are being collected
    print("\n[1] Testing metrics collection...")
    initial_metrics = router.get_metrics()
    print(f"   Initial metrics: {initial_metrics}")

    # Test 2: Register some routes
    print("\n[2] Testing route registration with metrics...")
    router.register("test", "handler1", dummy_handler)
    router.register("test", "handler2", dummy_handler)
    router.register("cache", "test-handler", dummy_handler)

    # Check metrics after registration
    metrics_after_reg = router.get_metrics()
    print(f"   Routes after registration: {router.list_routes()}")
    print(
        f"   Metrics after registration: resolve_total={metrics_after_reg['uri_router']['resolve_total']}, "
        f"register_total={metrics_after_reg['uri_router']['register_total']}"
    )

    # Test 3: Test route resolution with performance monitoring
    print("\n[3] Testing route resolution with performance monitoring...")
    for i in range(3):
        result = asyncio.run(router.resolve("bos://test/handler1"))
        print(f"   Resolution attempt {i + 1}: Success - {type(result).__name__}")

    # Check metrics after resolution
    metrics_after_resolve = router.get_metrics()
    print(
        f"   Metrics after resolution: resolve_total={metrics_after_resolve['uri_router']['resolve_total']}, "
        f"resolve_success={metrics_after_resolve['uri_router']['resolve_success']}"
    )

    # Test 4: Test fast path caching
    print("\n[4] Testing fast path caching...")
    print(f"   Cache stats before resolves: {router.get_route_cache_stats()}")

    # Multiple resolves of the same URI should increase cache hits
    for i in range(5):
        asyncio.run(router.resolve("bos://cache/test-handler"))
        print(f"   Cache resolve attempt {i + 1}: Success")

    cache_stats_after = router.get_route_cache_stats()
    print(f"   Cache stats after resolves: {cache_stats_after}")

    # Test 5: Test error handling and error metrics
    print("\n[5] Testing error handling and error metrics...")
    initial_error_count = metrics_after_resolve["uri_router"]["resolve_error"]
    router_logger = logging.getLogger("nucleus.Z_Microkernel.organs.uri_router")
    was_disabled = router_logger.disabled
    try:
        router_logger.disabled = True
        asyncio.run(router.resolve("bos://nonexistent/domain"))  # This should raise an error
        print("   ERROR: Expected exception was not raised")
    except KeyError as e:
        print(f"   Correctly caught exception: {type(e).__name__}: {e}")
    finally:
        router_logger.disabled = was_disabled

    metrics_after_error = router.get_metrics()
    print(
        f"   Error metrics: {initial_error_count} -> {metrics_after_error['uri_router']['resolve_error']}"
    )

    # Test 6: Test unregistration and metrics
    print("\n[6] Testing route unregistration...")
    unreg_result = router.unregister("test", "handler2")
    print(f"   Unregister result: {unreg_result}")

    metrics_after_unreg = router.get_metrics()
    print(f"   Routes after unregistration: {router.list_routes()}")
    print(
        f"   Unregistration metrics: unregister_total={metrics_after_unreg['uri_router']['unregister_total']}"
    )

    # Final metrics summary
    final_metrics = router.get_metrics()
    print("\n[7] Final metrics summary:")
    print(f"   - Total resolves: {final_metrics['uri_router']['resolve_total']}")
    print(f"   - Successful resolves: {final_metrics['uri_router']['resolve_success']}")
    print(f"   - Failed resolves: {final_metrics['uri_router']['resolve_error']}")
    print(f"   - Registrations: {final_metrics['uri_router']['register_total']}")
    print(f"   - Unregistrations: {final_metrics['uri_router']['unregister_total']}")
    print(f"   - Active routes: {final_metrics['uri_router']['active_routes']}")
    print(f"   - Cache hits: {final_metrics['uri_router']['cache']['hits']}")
    print(f"   - Cache misses: {final_metrics['uri_router']['cache']['misses']}")
    print(f"   - Cache hit rate: {final_metrics['uri_router']['cache']['hit_rate']:.2%}")

    # Z-Spore metrics verification
    print("\n[8] Z-Spore metrics verification...")
    print_metrics()

    all_metrics_ok = True

    resolve_total = registry.get_by_name("uri_router_resolve_total")
    resolve_duration = registry.get_by_name("uri_router_resolve_duration_ms")
    active_routes = registry.get_by_name("uri_router_active_routes")
    register_total = registry.get_by_name("uri_router_register_total")

    if resolve_total:
        print(f"   ✓ uri_router_resolve_total: {resolve_total.get()}")
    else:
        print("   ✗ uri_router_resolve_total not found")
        all_metrics_ok = False

    if resolve_duration:
        stats = resolve_duration.get_stats()
        print(f"   ✓ uri_router_resolve_duration_ms: count={stats['count']}, avg={stats['avg']:.4f}ms")
    else:
        print("   ✗ uri_router_resolve_duration_ms not found")
        all_metrics_ok = False

    if active_routes:
        print(f"   ✓ uri_router_active_routes: {active_routes.get()}")
    else:
        print("   ✗ uri_router_active_routes not found")
        all_metrics_ok = False

    if register_total:
        print(f"   ✓ uri_router_register_total: {register_total.get()}")
    else:
        print("   ✗ uri_router_register_total not found")
        all_metrics_ok = False

    print("\n" + "=" * 80)
    if all_metrics_ok:
        print("✅ All enhanced features tests completed successfully!")
    else:
        print("❌ Some Z-Spore metrics verifications failed!")
    print("=" * 80)

    return all_metrics_ok


if __name__ == "__main__":
    previous_disable = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        success = test_enhanced_features()
    finally:
        logging.disable(previous_disable)
    sys.exit(0 if success else 1)
