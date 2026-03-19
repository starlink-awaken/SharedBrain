# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---
from __future__ import annotations

"""
Comprehensive integration test for D-Harvest components

Tests end-to-end workflow with all components working together.
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
from organs.D_Harvest.orchestrator import HarvestOrchestrator
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector
from organs.D_Harvest.sources.credentials import Credential, CredentialInjector
from organs.D_Harvest.sources.lock import SourceLock
from organs.D_Harvest.sources.priority import HarvestPriorityQueue, Priority
from organs.D_Harvest.sources.registry import SourceRegistry


async def test_full_workflow():
    """Test complete harvest workflow"""
    print("=" * 60)
    print("D-Harvest Integration Test")
    print("=" * 60)

    results = []

    # Test 1: Component initialization
    print("\n[Test 1] Component Initialization")
    try:
        source_registry = SourceRegistry()
        source_lock = SourceLock()
        priority_queue = HarvestPriorityQueue()
        credential_injector = CredentialInjector()

        web_config = WebSourceConfig(
            url="https://example.com",
            timeout=10.0,
            max_retries=3
        )
        WebSourceConnector(web_config)
        extractor = HtmlContentExtractor()
        quality_gate = QualityGate()

        orchestrator = HarvestOrchestrator(
            source_registry=source_registry,
            content_extractor=extractor,
            quality_gate=quality_gate
        )

        print("  ✅ All components initialized successfully")
        results.append(("Component Initialization", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Initialization failed: {e}")
        results.append(("Component Initialization", "FAIL"))
        return results

    # Test 2: Source locking
    print("\n[Test 2] Source-Level Locking")
    try:
        lock_result = await source_lock.acquire("test-source", "test-holder")
        assert lock_result.acquired, "Failed to acquire lock"

        is_locked = await source_lock.is_locked("test-source")
        assert is_locked, "Source should be locked"

        # Test concurrent acquisition blocking
        lock_result2 = await source_lock.acquire("test-source", "test-holder-2")
        assert not lock_result2.acquired, "Should not acquire locked source"

        await source_lock.release("test-source", "test-holder")
        print("  ✅ Lock acquire/release/block working")
        results.append(("Source Locking", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Lock test failed: {e}")
        results.append(("Source Locking", "FAIL"))

    # Test 3: Priority queue
    print("\n[Test 3] Priority Queue")
    try:
        # Add jobs with different priorities
        await priority_queue.enqueue("source-1", Priority.URGENT)
        await priority_queue.enqueue("source-2", Priority.NORMAL)
        await priority_queue.enqueue("source-3", Priority.HIGH)

        # Check queue status
        status = await priority_queue.get_queue_status()
        assert status['urgent'] == 1, "Should have 1 urgent job"
        assert status['high'] == 1, "Should have 1 high job"

        # Dequeue should return urgent first
        job = await priority_queue.dequeue()
        assert job.source_id == "source-1", "Should return urgent job first"
        assert job.priority == Priority.URGENT, "Priority should be URGENT"

        print("  ✅ Priority ordering working correctly")
        results.append(("Priority Queue", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Priority queue test failed: {e}")
        results.append(("Priority Queue", "FAIL"))

    # Test 4: Credential injection
    print("\n[Test 4] Credential Injection")
    try:
        credential = Credential(
            credential_type="api_key",
            value="test-api-key-12345"
        )

        success = credential_injector.set_credential("test-source", credential)
        assert success, "Failed to set credential"

        retrieved = credential_injector.get_credential("test-source")
        assert retrieved is not None, "Failed to get credential"
        assert retrieved.value == "test-api-key-12345", "Credential value mismatch"

        # Test injection
        config = {"id": "test-source", "url": "https://api.example.com"}
        injected = credential_injector.inject_credentials(config)
        assert "headers" in injected, "Headers not injected"
        assert "Authorization" in injected["headers"], "Authorization header missing"
        assert "Bearer test-api-key-12345" in injected["headers"]["Authorization"], "Token mismatch"

        print("  ✅ Credential storage and injection working")
        results.append(("Credential Injection", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Credential test failed: {e}")
        results.append(("Credential Injection", "FAIL"))

    # Test 5: Quality gate
    print("\n[Test 5] Quality Gate Validation")
    try:
        from organs.D_Harvest.extractors.base import StructuredKnowledge

        # Valid item
        valid_item = StructuredKnowledge(
            uri="https://example.com/test",
            title="Test Article with Enough Content",
            body="This is a test article with sufficient content to pass quality validation. " * 10,
            metadata={}
        )

        validated = await quality_gate.validate([valid_item])
        assert len(validated) == 1, "Should have 1 validated item"
        assert validated[0].passed, "Item should pass"

        # Invalid item (too short)
        invalid_item = StructuredKnowledge(
            uri="https://example.com/short",
            title="Short",
            body="Too short",
            metadata={}
        )

        validated = await quality_gate.validate([invalid_item])
        assert len(validated) == 1, "Should have 1 validated item"
        assert not validated[0].passed, "Item should fail"

        print("  ✅ Quality gate validation working")
        results.append(("Quality Gate", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Quality gate test failed: {e}")
        results.append(("Quality Gate", "FAIL"))

    # Test 6: Checkpoint operations
    print("\n[Test 6] Checkpoint Operations")
    try:
        # Save checkpoint
        saved = await orchestrator.save_checkpoint(
            "test-source",
            "test_step",
            {"test": "data"}
        )
        assert saved, "Failed to save checkpoint"

        # Verify checkpoint
        verified = await orchestrator.verify_checkpoint("test-source")
        assert verified, "Checkpoint verification failed"

        # Load checkpoint
        loaded = await orchestrator.load_checkpoint("test-source")
        assert loaded is not None, "Failed to load checkpoint"
        assert loaded.step == "test_step", "Step mismatch"

        # Clear checkpoint
        cleared = await orchestrator.clear_checkpoint("test-source")
        assert cleared, "Failed to clear checkpoint"

        print("  ✅ Checkpoint save/verify/load/clear working")
        results.append(("Checkpoint Operations", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Checkpoint test failed: {e}")
        results.append(("Checkpoint Operations", "FAIL"))

    # Test 7: Monitoring metrics
    print("\n[Test 7] Monitoring Metrics Export")
    try:
        from organs.D_Harvest.monitoring.metrics import HarvestMetrics, MetricsCollector

        collector = MetricsCollector()
        metrics = HarvestMetrics(collector)

        # Record some metrics
        metrics.harvest_started("test-source")
        metrics.harvest_completed("test-source", items_count=100, duration_ms=250)
        metrics.insert_latency("test-source", latency_ms=150)

        # Export metrics
        prometheus_output = collector.export_prometheus()
        assert "d_harvest_harvests_completed_total" in prometheus_output, "Missing metric"
        assert "d_harvest_insert_latency_ms" in prometheus_output, "Missing latency metric"

        print("  ✅ Metrics collection and export working")
        results.append(("Monitoring Metrics", "PASS"))
    except Exception as e:  # noqa: BLE001
        print(f"  ❌ Metrics test failed: {e}")
        results.append(("Monitoring Metrics", "FAIL"))

    # Summary
    print("\n" + "=" * 60)
    print("INTEGRATION TEST RESULTS")
    print("=" * 60)

    passed = sum(1 for _, status in results if status == "PASS")
    total = len(results)

    for test_name, status in results:
        status_icon = "✅" if status == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All integration tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")

    return results


if __name__ == "__main__":
    asyncio.run(test_full_workflow())
