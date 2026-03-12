#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Uri Router Metrics ≡ Router
# 内涵 ≝ {Demo, Uri, Router, Metrics}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoUriRouterMetrics)}
# 功能 ⊢ {Demo_Uri, Uri_Router, Router_Init}
# =============================================================================

"""Test script for URIRouter metrics integration"""

import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skip(
    reason="diagnostic script — run manually for URIRouter metrics validation"
)

# Add paths
BOS_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))

from metrics import get_registry, print_metrics
from uri_router import URIRouter


def dummy_handler(*args, **kwargs):
    """Simple test handler"""
    return {"status": "ok"}


def test_uri_router_metrics():
    """Test that metrics are being collected correctly"""
    print("=" * 80)
    print("Testing URIRouter Metrics Integration")
    print("=" * 80)

    # Clear any existing metrics first
    registry = get_registry()
    registry.clear()

    # Create router
    router = URIRouter()

    # Test 1: Register some routes
    print("\n[1] Testing register()...")
    router.register("test", "resource1", dummy_handler)
    router.register("test", "resource2", dummy_handler)
    router.register("agent", "test-agent", dummy_handler)

    # Test 2: Resolve some URIs
    print("\n[2] Testing resolve()...")
    for i in range(5):
        try:
            router.resolve("bos://test/resource1")
        except Exception as e:
            print(f"  Resolve attempt {i + 1}: {e}")

    # Test 3: Unregister
    print("\n[3] Testing unregister()...")
    router.unregister("test", "resource2")

    # Test 4: More resolves
    print("\n[4] Testing more resolves...")
    for i in range(3):
        try:
            router.resolve("bos://agent/test-agent")
        except Exception as e:
            print(f"  Resolve attempt {i + 1}: {e}")

    # Print metrics
    print("\n" + "=" * 80)
    print("Metrics Results")
    print("=" * 80)
    print_metrics()

    # Verify metrics were created
    print("\n" + "=" * 80)
    print("Verification")
    print("=" * 80)

    resolve_total = registry.get_by_name("uri_router_resolve_total")
    resolve_duration = registry.get_by_name("uri_router_resolve_duration_ms")
    active_routes = registry.get_by_name("uri_router_active_routes")
    register_total = registry.get_by_name("uri_router_register_total")

    all_good = True

    if resolve_total:
        print(f"✓ uri_router_resolve_total: {resolve_total.get()}")
    else:
        print("✗ uri_router_resolve_total not found")
        all_good = False

    if resolve_duration:
        stats = resolve_duration.get_stats()
        print(f"✓ uri_router_resolve_duration_ms: count={stats['count']}, avg={stats['avg']:.4f}ms")
    else:
        print("✗ uri_router_resolve_duration_ms not found")
        all_good = False

    if active_routes:
        print(f"✓ uri_router_active_routes: {active_routes.get()}")
    else:
        print("✗ uri_router_active_routes not found")
        all_good = False

    if register_total:
        print(f"✓ uri_router_register_total: {register_total.get()}")
    else:
        print("✗ uri_router_register_total not found")
        all_good = False

    print("\n" + "=" * 80)
    if all_good:
        print("✅ All metrics tests PASSED!")
    else:
        print("❌ Some metrics tests FAILED!")
    print("=" * 80)

    return all_good


if __name__ == "__main__":
    success = test_uri_router_metrics()
    sys.exit(0 if success else 1)
