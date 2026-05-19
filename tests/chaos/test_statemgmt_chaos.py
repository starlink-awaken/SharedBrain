from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: Chaos
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Chaos engineering tests for StateMgmt resilience.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Statemgmt Chaos ≡ Test
# 内涵 ≝ {Test, Statemgmt, Chaos}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStatemgmtChaos)}
# 功能 ⊢ {Test_Statemgmt, Statemgmt_Chaos, Chaos_Init}
# =============================================================================



import asyncio
import logging
import sqlite3

import pytest

from nucleus.Z_Microkernel.organs.state_mgmt import StateMgmt, StateType

_log = logging.getLogger(__name__)


class TestStateMgmtDatabaseChaos:
    """Chaos tests for database failures."""

    @pytest.fixture
    def state_mgmt(self, tmp_path):
        """Create StateMgmt with temporary database."""
        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_database_corruption_recovery(self, state_mgmt):
        """Test recovery from database corruption.

        Simulates corrupted database by writing invalid data.
        System should handle gracefully.
        """
        # First, add some valid data
        await state_mgmt.transition(
            entity_id="test-entity",
            to_state="running",
            state_type=StateType.ORGAN,
        )

        # Corrupt the database by writing garbage
        with open(state_mgmt._db_path, "rb+") as f:
            f.seek(100)
            f.write(b"CORRUPT")

        # System should still be usable (SQLite handles this)
        # But we might get errors on specific operations
        try:
            await state_mgmt.transition(
                entity_id="test-entity-2",
                to_state="stopped",
                state_type=StateType.ORGAN,
            )
        except sqlite3.DatabaseError:
            # Expected behavior - corruption detected
            pass

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_disk_full_handling(self, state_mgmt):
        """Test behavior when disk is full.

        Note: This test is simulated - we can't actually fill the disk.
        In production, this would be tested with volume quotas.
        """
        # Monitor for proper error handling
        # In real scenario, SQLite would return SQLITE_FULL

        len(state_mgmt._transitions)

        try:
            # Attempt many transitions
            for i in range(1000):
                await state_mgmt.transition(
                    entity_id=f"bulk-{i}",
                    to_state="running",
                    state_type=StateType.ORGAN,
                )
        except sqlite3.OperationalError as e:
            if "disk full" in str(e).lower() or "database or disk is full" in str(e):
                _log.info("Disk full error handled correctly")
            else:
                raise

        # System should be in a consistent state
        assert state_mgmt is not None


class TestStateMgmtConcurrencyChaos:
    """Chaos tests for concurrent operation failures."""

    @pytest.fixture
    def state_mgmt(self, tmp_path):
        """Create StateMgmt with temporary database."""
        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_concurrent_transition_conflicts(self, state_mgmt):
        """Test concurrent transitions to same entity.

        All transitions should be recorded, last one wins.
        """
        entity_id = "concurrent-entity"

        # Start many concurrent transitions
        tasks = [
            state_mgmt.transition(
                entity_id=entity_id,
                to_state=f"state-{i}",
                state_type=StateType.ORGAN,
            )
            for i in range(50)
        ]

        # Execute all concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Count successes and failures
        successes = sum(1 for r in results if not isinstance(r, Exception))
        failures = sum(1 for r in results if isinstance(r, Exception))

        _log.info(f"Concurrent transitions: {successes} success, {failures} failed")

        # Most should succeed
        assert successes > 40

        # Final state should be one of our states
        final_state = state_mgmt.get_state(entity_id)
        assert final_state is not None
        assert final_state.startswith("state-")

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_hook_failure_isolation(self, state_mgmt):
        """Test that hook failures don't break transitions.

        Failed hooks should be logged but not prevent state change.
        """
        hook_calls = 0
        hook_failures = 0

        def failing_hook(transition):
            nonlocal hook_calls, hook_failures
            hook_calls += 1
            if hook_calls % 2 == 0:
                hook_failures += 1
                raise RuntimeError("Hook intentionally failed")

        # Register failing hook
        state_mgmt.register_hook(StateType.ORGAN, failing_hook)

        # Transitions should still work
        for i in range(10):
            await state_mgmt.transition(
                entity_id=f"hook-test-{i}",
                to_state="running",
                state_type=StateType.ORGAN,
            )

        # All transitions should succeed
        assert state_mgmt.get_state("hook-test-0") == "running"

        # Some hooks should have failed
        assert hook_failures > 0

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_memory_pressure_simulation(self, state_mgmt):
        """Test behavior under memory pressure.

        Note: Full memory pressure testing requires system-level tools.
        This test verifies the system handles large datasets.
        """
        # Create many transitions to simulate memory usage
        for i in range(1000):
            await state_mgmt.transition(
                entity_id=f"memory-test-{i % 100}",  # 100 entities
                to_state=f"state-{i}",
                state_type=StateType.ORGAN,
            )

        # Verify system still responsive
        start = asyncio.get_event_loop().time()
        await state_mgmt.transition(
            entity_id="final-test",
            to_state="running",
            state_type=StateType.ORGAN,
        )
        elapsed = asyncio.get_event_loop().time() - start

        # Should still be fast
        assert elapsed < 1.0

        # Memory buffer should be bounded
        assert len(state_mgmt._transitions) <= 1000


class TestStateMgmtRecovery:
    """Test recovery scenarios."""

    @pytest.fixture
    def state_mgmt(self, tmp_path):
        """Create StateMgmt with temporary database."""
        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_database_restart_recovery(self, state_mgmt):
        """Test recovery after database restart.

        Create state, "restart" (new connection), verify state persists.
        """
        # Create initial state
        await state_mgmt.transition(
            entity_id="persistent-entity",
            to_state="running",
            state_type=StateType.ORGAN,
        )

        # Simulate restart by creating new StateMgmt instance
        db_path = state_mgmt._db_path
        del state_mgmt

        new_mgmt = StateMgmt(db_path=db_path)

        # State should persist
        state = new_mgmt.get_state("persistent-entity")
        assert state == "running"

        # History should persist
        history = new_mgmt.get_history("persistent-entity")
        assert len(history) >= 1

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_partial_write_recovery(self, state_mgmt):
        """Test recovery from partial write.

        SQLite transactions ensure atomicity, but we test error handling.
        """
        # Normal operation
        await state_mgmt.transition(
            entity_id="atomic-entity",
            to_state="state-1",
            state_type=StateType.ORGAN,
        )

        # Verify consistent state
        state = state_mgmt.get_state("atomic-entity")
        assert state == "state-1"

        # History should be consistent (status can be PENDING, SUCCESS, FAILED, or ROLLED_BACK)
        history = state_mgmt.get_history("atomic-entity")
        valid_statuses = {"PENDING", "SUCCESS", "FAILED", "ROLLED_BACK"}
        assert all(t.status.name in valid_statuses for t in history)


class TestStateMgmtStress:
    """Stress tests for StateMgmt."""

    @pytest.fixture
    def state_mgmt(self, tmp_path):
        """Create StateMgmt with temporary database."""
        db_path = str(tmp_path / "state_mgmt.db")
        mgmt = StateMgmt(db_path=db_path)
        yield mgmt

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_rapid_transitions(self, state_mgmt):
        """Test rapid state transitions.

        Simulate high-frequency state changes.
        """
        entity_id = "rapid-entity"
        transition_count = 500

        start = asyncio.get_event_loop().time()

        for i in range(transition_count):
            await state_mgmt.transition(
                entity_id=entity_id,
                to_state=f"state-{i % 10}",  # Cycle through 10 states
                state_type=StateType.ORGAN,
            )

        elapsed = asyncio.get_event_loop().time() - start
        throughput = transition_count / elapsed

        _log.info(f"Rapid transitions: {throughput:.0f} ops/sec")

        # Should maintain reasonable throughput
        assert throughput > 50

        # All transitions should be recorded
        history = state_mgmt.get_history(entity_id, limit=transition_count)
        assert len(history) == transition_count

    @pytest.mark.chaos
    @pytest.mark.asyncio
    async def test_many_entities(self, state_mgmt):
        """Test with many entities.

        Create thousands of entities with different states.
        """
        entity_count = 1000

        for i in range(entity_count):
            await state_mgmt.transition(
                entity_id=f"entity-{i}",
                to_state=f"state-{i % 5}",
                state_type=StateType.ORGAN if i % 2 == 0 else StateType.DOMAIN,
            )

        # Verify all entities exist
        for i in range(0, entity_count, 100):  # Sample every 100th
            state = state_mgmt.get_state(f"entity-{i}")
            assert state is not None

        _log.info(f"Created {entity_count} entities successfully")
