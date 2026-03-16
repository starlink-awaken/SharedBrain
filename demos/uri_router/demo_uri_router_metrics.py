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

"""Test script for URIRouter metrics integration."""

import asyncio
import importlib.util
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
    reason="diagnostic script — run manually for URIRouter metrics validation"
)

ensure_project_root_on_sys_path()

from nucleus.Z_Microkernel.organs.uri_router import URIRouter
from nucleus.Z_Spore.engine.metrics import get_registry, print_metrics


def dummy_handler(*_args, **_kwargs):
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
        handler = asyncio.run(router.resolve("bos://test/resource1"))
        print(f"  Resolve attempt {i + 1}: {type(handler).__name__}")

    # Test 3: Unregister
    print("\n[3] Testing unregister()...")
    router.unregister("test", "resource2")

    # Test 4: More resolves
    print("\n[4] Testing more resolves...")
    for i in range(3):
        handler = asyncio.run(router.resolve("bos://agent/test-agent"))
        print(f"  Resolve attempt {i + 1}: {type(handler).__name__}")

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
