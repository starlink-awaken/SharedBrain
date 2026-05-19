from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Performance
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Performance benchmarks for StateMgmt component.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Statemgmt Performance ≡ Test
# 内涵 ≝ {Test, Statemgmt, Performance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStatemgmtPerformance)}
# 功能 ⊢ {Test_Statemgmt, Statemgmt_Performance, Performance_Init}
# =============================================================================



import asyncio
import logging
import tempfile
import time
from pathlib import Path

import pytest

_log = logging.getLogger(__name__)


class TestStateTransitionPerformance:
    """Benchmark state transition performance."""

    @pytest.fixture
    def state_mgmt(self, tmp_path):
        """Create StateMgmt with temporary database."""
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt

        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_state_transition_latency(self, state_mgmt):
        """Benchmark state transition with persistence.

        Target: < 10ms per transition
        """
        iterations = 100
        start = time.perf_counter()

        for i in range(iterations):
            await state_mgmt.transition(
                entity_id=f"test-{i % 10}",  # Reuse some entities
                to_state=f"state-{i}",
                state_type=StateType.ORGAN,
            )

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"State transition avg latency: {avg_latency_ms:.3f}ms")

        assert avg_latency_ms < 10.0, f"Target: <10ms, Got: {avg_latency_ms:.3f}ms"

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_state_transition_throughput(self, state_mgmt):
        """Benchmark state transition throughput.

        Target: > 100 transitions/second
        """
        duration = 1.0  # seconds
        start = time.perf_counter()
        count = 0

        while time.perf_counter() - start < duration:
            await state_mgmt.transition(
                entity_id=f"test-{count}",
                to_state="running",
                state_type=StateType.ORGAN,
            )
            count += 1

        throughput = count / duration
        _log.info(f"State transition throughput: {throughput:.0f} ops/sec")

        assert throughput > 100, f"Target: >100 ops/sec, Got: {throughput:.0f}"


class TestStateQueryPerformance:
    """Benchmark state query performance."""

    @pytest.fixture
    def state_mgmt_with_data(self, tmp_path):
        """Create StateMgmt with sample data."""
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)

        # Add some data
        async def populate():
            for i in range(100):
                await mgmt.transition(
                    entity_id=f"entity-{i}",
                    to_state="running",
                    state_type=StateType.ORGAN,
                )

        asyncio.run(populate())

        yield mgmt

    @pytest.mark.benchmark
    def test_get_state_latency(self, state_mgmt_with_data):
        """Benchmark get_state latency.

        Target: < 1ms per query
        """
        mgmt = state_mgmt_with_data

        iterations = 1000
        start = time.perf_counter()

        for i in range(iterations):
            mgmt.get_state(f"entity-{i % 100}")

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"get_state avg latency: {avg_latency_ms:.4f}ms")

        assert avg_latency_ms < 1.0, f"Target: <1ms, Got: {avg_latency_ms:.4f}ms"

    @pytest.mark.benchmark
    def test_get_history_latency(self, state_mgmt_with_data):
        """Benchmark get_history latency for 1000 records.

        Target: < 50ms for 1000 records
        """
        from nucleus.Z_Microkernel.organs.state_mgmt import StateType

        mgmt = state_mgmt_with_data

        # Add more history to one entity
        async def add_history():
            for i in range(1000):
                await mgmt.transition(
                    entity_id="history-entity",
                    to_state=f"state-{i % 5}",
                    state_type=StateType.ORGAN,
                )

        asyncio.run(add_history())

        start = time.perf_counter()
        history = mgmt.get_history("history-entity", limit=1000)
        elapsed = time.perf_counter() - start

        elapsed_ms = elapsed * 1000

        _log.info(f"get_history (1000 records): {elapsed_ms:.2f}ms")

        assert elapsed_ms < 50.0, f"Target: <50ms, Got: {elapsed_ms:.2f}ms"
        assert len(history) == 1000


class TestHookPerformance:
    """Benchmark hook execution performance."""

    @pytest.fixture
    def state_mgmt_with_hooks(self, tmp_path):
        """Create StateMgmt with registered hooks."""
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)

        # Register some hooks
        self.hook_calls = 0

        def counting_hook(transition):
            self.hook_calls += 1

        mgmt.register_hook(StateType.ORGAN, counting_hook)
        mgmt.register_hook(StateType.ORGAN, counting_hook)  # Second hook

        yield mgmt

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_hook_execution_latency(self, state_mgmt_with_hooks):
        """Benchmark hook execution latency.

        Target: < 1ms per hook
        """
        mgmt = state_mgmt_with_hooks

        iterations = 100
        start = time.perf_counter()

        for i in range(iterations):
            await mgmt.transition(
                entity_id=f"hook-test-{i}",
                to_state="running",
                state_type=StateType.ORGAN,
            )

        elapsed = time.perf_counter() - start
        avg_latency_ms = (elapsed / iterations) * 1000

        _log.info(f"Transition with hooks avg latency: {avg_latency_ms:.3f}ms")
        _log.info(f"Hook calls: {self.hook_calls}")

        # Should still be reasonable with hooks
        assert avg_latency_ms < 15.0  # Slightly higher than without hooks


class TestConcurrentStateTransitions:
    """Benchmark concurrent state transitions."""

    @pytest.fixture
    def state_mgmt(self):
        """Create StateMgmt with temporary database."""
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name

        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

        Path(db_path).unlink(missing_ok=True)

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_concurrent_transitions_10(self, state_mgmt):
        """Benchmark 10 concurrent transitions."""
        async def transition(i):
            await state_mgmt.transition(
                entity_id=f"concurrent-{i}",
                to_state="running",
                state_type=StateType.ORGAN,
            )

        start = time.perf_counter()
        await asyncio.gather(*[transition(i) for i in range(10)])
        elapsed = time.perf_counter() - start

        _log.info(f"10 concurrent transitions: {elapsed*1000:.2f}ms")

        # Should complete in < 100ms
        assert elapsed < 0.1

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_concurrent_transitions_50(self, state_mgmt):
        """Benchmark 50 concurrent transitions."""
        async def transition(i):
            await state_mgmt.transition(
                entity_id=f"concurrent-{i}",
                to_state="running",
                state_type=StateType.ORGAN,
            )

        start = time.perf_counter()
        await asyncio.gather(*[transition(i) for i in range(50)])
        elapsed = time.perf_counter() - start

        _log.info(f"50 concurrent transitions: {elapsed*1000:.2f}ms")

        # Should complete in < 500ms
        assert elapsed < 0.5


class TestDatabasePerformance:
    """Benchmark database operations."""

    @pytest.mark.benchmark
    @pytest.mark.asyncio
    async def test_database_size_growth(self, tmp_path):
        """Measure database size growth with many transitions."""
        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)

        # Add 10000 transitions
        for i in range(10000):
            await mgmt.transition(
                entity_id=f"size-test-{i % 100}",  # 100 entities
                to_state=f"state-{i}",
                state_type=StateType.ORGAN,
            )

        # Check file size
        db_size = Path(db_path).stat().st_size
        _log.info(f"Database size (10000 transitions): {db_size / 1024:.1f}KB")

        # Should be reasonable (< 10MB)
        assert db_size < 10 * 1024 * 1024


class TestMemoryUsage:
    """Benchmark memory usage."""

    @pytest.mark.benchmark
    def test_state_mgmt_memory_overhead(self):
        """Measure StateMgmt memory overhead."""
        import sys

        from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt

        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            db_path = tmp.name

        mgmt = StateMgmt(db_path=db_path)

        # Estimate memory
        size = sys.getsizeof(mgmt)
        size += sys.getsizeof(mgmt._transitions)
        size += sys.getsizeof(mgmt._hooks)

        _log.info(f"StateMgmt memory overhead: ~{size / 1024:.1f}KB")

        Path(db_path).unlink(missing_ok=True)

        # Should be minimal (< 1MB)
        assert size < 1024 * 1024
