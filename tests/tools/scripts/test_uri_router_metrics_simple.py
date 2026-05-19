from __future__ import annotations

#!/usr/bin/env python3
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
# Test Uri Router Metrics Simple ≡ Test
# 内涵 ≝ {Test, Uri, Router, Metrics, Simple}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriRouterMetricsSimple)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================

"""Simple test script for URIRouter metrics integration"""

import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.tools.scripts.bootstrap import ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path()

from nucleus.Z_Spore.engine import uri_router as uri_router_module
from nucleus.Z_Spore.engine.metrics import MetricsRegistry


def test_metrics_classes():
    """Test that metrics classes work correctly"""
    print("=" * 80)
    print("Testing Metrics Classes Directly")
    print("=" * 80)

    registry = MetricsRegistry()

    # Create metrics like URIRouter does
    resolve_total = registry.counter(
        "uri_router_resolve_total", "Total number of URI resolve calls"
    )
    resolve_duration = registry.histogram(
        "uri_router_resolve_duration_ms", "URI resolve duration in milliseconds"
    )
    active_routes = registry.gauge("uri_router_active_routes", "Number of active registered routes")
    register_total = registry.counter(
        "uri_router_register_total", "Total number of route register calls"
    )

    # Simulate URIRouter operations
    print("\nSimulating URIRouter operations...")

    # Register some routes
    register_total.inc()
    register_total.inc()
    register_total.inc()
    active_routes.set(3)

    # Resolve some URIs
    for _i in range(5):
        resolve_total.inc()
        start_time = time.perf_counter()
        time.sleep(0.001)  # Simulate work
        duration = (time.perf_counter() - start_time) * 1000
        resolve_duration.observe(duration)

    # Unregister one
    active_routes.set(2)

    # More resolves
    for _i in range(3):
        resolve_total.inc()
        start_time = time.perf_counter()
        time.sleep(0.002)  # Simulate work
        duration = (time.perf_counter() - start_time) * 1000
        resolve_duration.observe(duration)

    # Print metrics
    print("\n" + "=" * 80)
    print("Metrics Results")
    print("=" * 80)

    snapshots = registry.get_all()
    for snapshot in snapshots:
        labels_str = ", ".join([f"{k}={v}" for k, v in snapshot.labels.items()])
        labels_str = f" [{labels_str}]" if labels_str else ""
        print(f"\n{snapshot.name}{labels_str}")
        print(f"  类型: {snapshot.type}")
        print(f"  值: {snapshot.value:.4f}")

        metric = registry.get_by_name(snapshot.name)
        if hasattr(metric, "get_stats"):
            stats = metric.get_stats()
            print("  统计:")
            print(f"    总数: {stats['count']}")
            print(f"    总和: {stats['sum']:.4f}")
            print(f"    平均: {stats['avg']:.4f}")

    # Verify metrics
    print("\n" + "=" * 80)
    print("Verification")
    print("=" * 80)

    all_good = True

    if resolve_total.get() == 8:
        print(f"✓ uri_router_resolve_total: {resolve_total.get()} (expected: 8)")
    else:
        print(f"✗ uri_router_resolve_total: {resolve_total.get()} (expected: 8)")
        all_good = False

    if register_total.get() == 3:
        print(f"✓ uri_router_register_total: {register_total.get()} (expected: 3)")
    else:
        print(f"✗ uri_router_register_total: {register_total.get()} (expected: 3)")
        all_good = False

    if active_routes.get() == 2:
        print(f"✓ uri_router_active_routes: {active_routes.get()} (expected: 2)")
    else:
        print(f"✗ uri_router_active_routes: {active_routes.get()} (expected: 2)")
        all_good = False

    stats = resolve_duration.get_stats()
    if stats["count"] == 8:
        print(f"✓ uri_router_resolve_duration_ms: count={stats['count']} (expected: 8)")
    else:
        print(f"✗ uri_router_resolve_duration_ms: count={stats['count']} (expected: 8)")
        all_good = False

    print("\n" + "=" * 80)
    if all_good:
        print("✅ All metrics tests PASSED!")
    else:
        print("❌ Some metrics tests FAILED!")
    print("=" * 80)

    return all_good


def test_uri_router_import():
    """Test that uri_router imports correctly"""
    print("\n" + "=" * 80)
    print("Testing URIRouter Import")
    print("=" * 80)

    try:
        assert hasattr(uri_router_module, "URIRouter")
        assert hasattr(uri_router_module, "Router")
        print("✓ URIRouter module can be loaded")

        source = Path(uri_router_module.__file__).read_text(encoding="utf-8")
        lines = source.splitlines()

        checks = [
            "from nucleus.Z_Microkernel.mesh.routing.uri_router import Router, URIRouter" in source,
            "shared.router.uri_router" in source,
            not any(line.lstrip().startswith("sys.path.insert(") for line in lines),
            '__all__ = ["URIRouter", "Router"]' in source,
        ]

        if all(checks):
            print("✓ Canonical URI router delegation found in source code")
            return True
        else:
            print("✗ URI router delegation wiring missing")
            print(f"  Checks: {checks}")
            return False

    except (ImportError, AttributeError, OSError, AssertionError) as e:
        print(f"✗ URIRouter import failed: {e}")
        return False


if __name__ == "__main__":
    success1 = test_metrics_classes()
    success2 = test_uri_router_import()
    sys.exit(0 if (success1 and success2) else 1)
