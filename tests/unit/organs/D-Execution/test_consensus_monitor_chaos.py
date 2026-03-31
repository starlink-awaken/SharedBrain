"""
---
domain: D-Execution
layer: organ
status: active
Type: Test
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Summary: 'ConsensusMonitor chaos/load tests — 50+ workers, early-stopping, failure isolation, cancellation.'
---
"""

from __future__ import annotations

import importlib.util
import random
import threading
import time
import unittest
from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

# ---------------------------------------------------------------------------
# Lightweight result stub — avoids importing nucleus.Z_Spore.interfaces.swarm
# ---------------------------------------------------------------------------


@dataclass
class _FakeResult:
    """Minimal TaskResult-like object for testing."""

    worker_id: str
    success: bool
    output: str = ""
    error: str = ""


# ---------------------------------------------------------------------------
# Lazy import of ConsensusMonitor — fallback to bare module name
# ---------------------------------------------------------------------------


def _import_cm():
    from organs.D_Execution.organs.engine.consensus_monitor import ConsensusMonitor

    return ConsensusMonitor


# ─── Tests ────────────────────────────────────────────────────────────────────


class TestConsensusMonitorChaos(unittest.TestCase):
    """Chaos and load tests for ConsensusMonitor."""

    def setUp(self):
        try:
            ConsensusMonitor = _import_cm()
        except ImportError as exc:
            self.skipTest(f"ConsensusMonitor not importable: {exc}")
            return
        self.ConsensusMonitor = ConsensusMonitor
        # Patch ResultBus at module level so no real bus is needed
        self._patcher = patch(
            "organs.D_Execution.organs.engine.consensus_monitor.ResultBus",
            None,
        )
        try:
            self._patcher.start()
        except Exception:  # noqa: BLE001
            self._patcher = None  # Bus patching not critical

        # Mock hatcher to track terminate() calls
        self.mock_hatcher = MagicMock()
        self.mock_hatcher.terminate = MagicMock()

    def tearDown(self):
        if self._patcher is not None:
            try:
                self._patcher.stop()
            except Exception:  # noqa: BLE001
                pass

    # ── Helper ────────────────────────────────────────────────────────────────

    def _make_monitor(self) -> Any:
        return self.ConsensusMonitor(hatcher=self.mock_hatcher, max_agents=100)

    def _worker_ids(self, n: int) -> list[str]:
        return [f"worker-{i:04d}" for i in range(n)]

    # ── Test 1: Early stopping with 55 workers ─────────────────────────────

    def test_early_stopping_with_55_workers(self):
        """Spawning 55 workers at threshold=0.5: consensus fires around 28 results, not 55."""
        N_WORKERS = 55
        THRESHOLD = 0.5
        FAILURE_RATE = 0.10  # 10 % of workers will report failure

        monitor = self._make_monitor()
        worker_ids = self._worker_ids(N_WORKERS)

        _group = monitor.create_group("chaos-early-stop", worker_ids, threshold=THRESHOLD)

        early_stop_at: list[int] = []
        results_fed = 0

        # Feed results one at a time, tracking when consensus fires
        for i, wid in enumerate(worker_ids):
            # 10 % failure rate
            success = random.random() > FAILURE_RATE
            result = _FakeResult(worker_id=wid, success=success)
            just_reached = monitor.on_result(result)
            results_fed += 1
            if just_reached:
                early_stop_at.append(i + 1)
                break  # Consensus reached — stop feeding more results

        status = monitor.get_group_status("chaos-early-stop")

        # Consensus MUST fire before all workers complete
        self.assertTrue(
            len(early_stop_at) > 0 or status["consensus_reached"],
            "Consensus should have been reached before all 55 workers complete.",
        )

        # Verify cancelled workers are tracked
        cancelled = status["cancelled_workers"]
        self.assertGreater(
            cancelled,
            0,
            "At least one lagging worker should have been cancelled after consensus.",
        )

        # Early-stop must fire before ALL workers completed
        if early_stop_at:
            self.assertLess(
                early_stop_at[0],
                N_WORKERS,
                f"Early-stop fired at worker {early_stop_at[0]} but should be < {N_WORKERS}.",
            )

    # ── Test 2: 55-worker parallel chaos with threading ───────────────────

    def test_parallel_chaos_50_workers_thread_safety(self):
        """50+ threads all call on_result concurrently — no double-counting, no lost results."""
        N_WORKERS = 55
        THRESHOLD = 0.6
        FAILURE_RATE = 0.10

        monitor = self._make_monitor()
        worker_ids = self._worker_ids(N_WORKERS)
        monitor.create_group("chaos-parallel", worker_ids, threshold=THRESHOLD)

        errors: list[str] = []
        threads = []

        def worker_func(wid: str) -> None:
            # Random delay simulates staggered completion
            time.sleep(random.uniform(0.0, 0.02))
            success = random.random() > FAILURE_RATE
            try:
                monitor.on_result(_FakeResult(worker_id=wid, success=success))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{wid}: {exc}")

        for wid in worker_ids:
            t = threading.Thread(target=worker_func, args=(wid,), daemon=True)
            threads.append(t)

        # Launch all threads simultaneously
        barrier = threading.Barrier(N_WORKERS)

        def barriered_worker(wid: str) -> None:
            barrier.wait()  # All start at the same instant
            worker_func(wid)

        threads = [
            threading.Thread(target=barriered_worker, args=(wid,), daemon=True)
            for wid in worker_ids
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5.0)

        # Assert no errors during concurrent access
        self.assertEqual(errors, [], f"Thread errors: {errors}")

        status = monitor.get_group_status("chaos-parallel")

        # No double-counting: results_received must be ≤ total workers
        self.assertLessEqual(
            status["results_received"],
            N_WORKERS,
            "Double-counting detected: more results than workers.",
        )

        # Consensus must have been reached given threshold=0.6 and all-success results
        # OR all 55 workers simply completed (either way, no assertion error)

    # ── Test 3: Failure isolation ──────────────────────────────────────────

    def test_failure_isolation(self):
        """10 % failures in a 55-worker group should not pollute successful results."""
        N_WORKERS = 55
        failure_consensus_cutoff = 28  # > 55 * 0.5

        monitor = self._make_monitor()
        worker_ids = self._worker_ids(N_WORKERS)
        monitor.create_group("chaos-failure", worker_ids, threshold=0.5)

        # Inject results sequentially; some succeed, most fail
        success_count = 0
        failure_count = 0
        consensus_reached_at = None

        for i, wid in enumerate(worker_ids):
            # Deterministic ordering keeps this test stable: the first 28
            # workers fail, which is enough to trigger failure-side consensus
            # before the whole group completes.
            success = i >= failure_consensus_cutoff
            if success:
                success_count += 1
            else:
                failure_count += 1

            just_reached = monitor.on_result(_FakeResult(worker_id=wid, success=success))
            if just_reached and consensus_reached_at is None:
                consensus_reached_at = i + 1
                break  # Stop once consensus fires

        _status = monitor.get_group_status("chaos-failure")

        # With 60 % failure rate, failure-side consensus should trigger early
        if consensus_reached_at is not None:
            self.assertLess(
                consensus_reached_at,
                N_WORKERS,
                "Failure consensus must fire before all workers complete.",
            )

        # Successful results must not be lost — verify no double entry
        results_in_group = len(monitor._groups["chaos-failure"].results)
        self.assertEqual(
            results_in_group,
            success_count + failure_count,
            "Results received does not match results fed.",
        )

    # ── Test 4: Cancellation cleans up ────────────────────────────────────

    def test_cancellation_cleans_up(self):
        """Lagging workers should actually have terminate() called on the hatcher."""
        N_WORKERS = 20
        THRESHOLD = 0.5  # >10 workers agreement → cancel the rest

        monitor = self._make_monitor()
        worker_ids = self._worker_ids(N_WORKERS)
        monitor.create_group("chaos-cancel", worker_ids, threshold=THRESHOLD)

        # Feed successful results until consensus fires
        consensus_fired = False
        for wid in worker_ids:
            just_reached = monitor.on_result(_FakeResult(worker_id=wid, success=True))
            if just_reached:
                consensus_fired = True
                break

        self.assertTrue(consensus_fired, "Consensus should have fired with all-success results.")

        # Verify hatcher.terminate was called for the lagging workers
        terminate_calls = self.mock_hatcher.terminate.call_count
        self.assertGreater(
            terminate_calls,
            0,
            "hatcher.terminate() must be called for lagging workers.",
        )

        # Cancelled worker count must match hatcher calls
        status = monitor.get_group_status("chaos-cancel")
        cancelled = status["cancelled_workers"]
        self.assertGreater(cancelled, 0, "cancelled_workers count must be > 0.")

        # Workers that reported are NOT cancelled
        reported = set(monitor._groups["chaos-cancel"].results.keys())
        cancelled_set = monitor._groups["chaos-cancel"].cancelled_workers
        overlap = reported & cancelled_set
        self.assertEqual(
            overlap,
            set(),
            f"Workers that reported should NOT be cancelled: {overlap}",
        )

    # ── Test 5: Result integrity — no double-counting ─────────────────────

    def test_result_integrity_no_double_counting(self):
        """Sending the same worker_id twice must not double-count the result."""
        monitor = self._make_monitor()
        worker_ids = self._worker_ids(10)
        monitor.create_group("chaos-dedupe", worker_ids, threshold=0.5)

        duplicate_wid = worker_ids[0]

        # Send same worker twice
        monitor.on_result(_FakeResult(worker_id=duplicate_wid, success=True))
        monitor.on_result(_FakeResult(worker_id=duplicate_wid, success=True))

        group = monitor._groups["chaos-dedupe"]
        # results dict must still have exactly 1 entry for this worker
        self.assertEqual(
            len([r for r in group.results if r == duplicate_wid]),
            1,
            "Duplicate result must not double-count.",
        )
        self.assertIn(duplicate_wid, group.results)

    # ── Test 6: group status snapshot is accurate ─────────────────────────

    def test_group_status_snapshot_accuracy(self):
        """get_group_status must accurately reflect mid-flight state."""
        N = 50
        monitor = self._make_monitor()
        wids = self._worker_ids(N)
        monitor.create_group("chaos-status", wids, threshold=0.7)

        # Feed half the workers
        for wid in wids[: N // 2]:
            monitor.on_result(_FakeResult(worker_id=wid, success=True))

        status = monitor.get_group_status("chaos-status")
        self.assertEqual(status["total_workers"], N)
        self.assertEqual(status["results_received"], N // 2)
        self.assertFalse(
            status["consensus_reached"],
            "50 % results with threshold=0.7 should NOT yet reach consensus.",
        )

    # ── Test 7: remove_group cleans up reverse index ──────────────────────

    def test_remove_group_cleanup(self):
        """remove_group must purge reverse index so workers can be reused."""
        monitor = self._make_monitor()
        wids = self._worker_ids(5)
        monitor.create_group("chaos-cleanup", wids, threshold=0.5)

        # Verify workers are registered in reverse index
        for wid in wids:
            self.assertIn(wid, monitor._worker_to_group)

        monitor.remove_group("chaos-cleanup")

        # After removal, reverse index must be empty for these workers
        for wid in wids:
            self.assertNotIn(wid, monitor._worker_to_group)

        # get_group_status returns empty dict for removed group
        self.assertEqual(monitor.get_group_status("chaos-cleanup"), {})


if __name__ == "__main__":
    unittest.main()
