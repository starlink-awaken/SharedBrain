from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for ConsensusMonitor — Parallel-Probe early stopping, consensus
  detection, worker cancellation, thread safety, and ResultBus integration.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_ConsensusMonitor ≡ Test
# 内涵 ≝ {Test, Consensus, EarlyStopping}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, ConsensusMonitor)}
# 功能 ⊢ {Test_Group, Test_Consensus, Test_Cancel, Test_ThreadSafety}
# =============================================================================

import threading
import time
import unittest
from dataclasses import dataclass
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Minimal TaskResult stub (mirrors nucleus.Z_Spore.interfaces.swarm.TaskResult)
# ---------------------------------------------------------------------------


@dataclass
class _TR:
    """Lightweight TaskResult stub for isolation from nucleus imports."""

    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0
    error: str = ""


def _make_result(worker_id: str, *, success: bool = True) -> _TR:
    return _TR(
        task_id=f"T-{worker_id[:6]}",
        worker_id=worker_id,
        success=success,
        output="ok" if success else "",
        error="" if success else "failure",
    )


# ---------------------------------------------------------------------------
# Import subject under test — patch ResultBus before import so auto-subscribe
# in create_group() doesn't call the real bus.
# ---------------------------------------------------------------------------


# Build a reusable ResultBus mock factory
def _make_result_bus_mock():
    mock_bus = MagicMock()
    mock_bus.subscribe = MagicMock()
    mock_bus.post_result = MagicMock()
    return mock_bus


# We patch result_bus at the module level used inside consensus_monitor.py
_BUS_PATCH_TARGET = "organs.D_Execution.organs.engine.consensus_monitor.ResultBus"


class _PatchedImport:
    """Context manager / helper that patches ResultBus for import and usage."""

    def __init__(self):
        self.mock_bus = _make_result_bus_mock()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


from organs.D_Execution.organs.engine.consensus_monitor import ConsensusGroup, ConsensusMonitor

# ===========================================================================
# Tests
# ===========================================================================


class TestConsensusGroupDefaults(unittest.TestCase):
    """Tests for ConsensusGroup dataclass creation and field defaults."""

    def test_group_id_set(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1", "w2"])
        self.assertEqual(g.group_id, "g1")

    def test_worker_ids_stored(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1", "w2", "w3"])
        self.assertEqual(g.worker_ids, ["w1", "w2", "w3"])

    def test_default_threshold(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"])
        self.assertEqual(g.threshold, 0.5)

    def test_custom_threshold(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"], threshold=0.67)
        self.assertAlmostEqual(g.threshold, 0.67)

    def test_results_default_empty(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"])
        self.assertEqual(g.results, {})

    def test_cancelled_workers_default_empty_set(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"])
        self.assertIsInstance(g.cancelled_workers, set)
        self.assertEqual(len(g.cancelled_workers), 0)

    def test_consensus_not_reached_by_default(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"])
        self.assertFalse(g.consensus_reached)

    def test_consensus_result_none_by_default(self):
        g = ConsensusGroup(group_id="g1", worker_ids=["w1"])
        self.assertIsNone(g.consensus_result)

    def test_created_at_set_to_recent_time(self):
        before = time.time()
        g = ConsensusGroup(group_id="g1", worker_ids=[])
        after = time.time()
        self.assertGreaterEqual(g.created_at, before)
        self.assertLessEqual(g.created_at, after)


class TestConsensusMonitorInit(unittest.TestCase):
    """Tests for ConsensusMonitor construction."""

    def _make_monitor(self, hatcher=None):
        mock_bus = _make_result_bus_mock()
        with patch(_BUS_PATCH_TARGET, autospec=False) as MockBus:
            MockBus.get_instance.return_value = mock_bus
            monitor = ConsensusMonitor(hatcher=hatcher)
        return monitor

    def test_init_without_hatcher(self):
        monitor = ConsensusMonitor(hatcher=None)
        self.assertIsNone(monitor._hatcher)

    def test_init_with_hatcher(self):
        hatcher = MagicMock()
        monitor = ConsensusMonitor(hatcher=hatcher)
        self.assertIs(monitor._hatcher, hatcher)

    def test_groups_empty_on_init(self):
        monitor = ConsensusMonitor()
        self.assertEqual(monitor._groups, {})

    def test_worker_to_group_empty_on_init(self):
        monitor = ConsensusMonitor()
        self.assertEqual(monitor._worker_to_group, {})


class TestCreateGroup(unittest.TestCase):
    """Tests for create_group() registration and ResultBus subscription."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()

    def _make_monitor(self):
        return ConsensusMonitor(hatcher=self.hatcher)

    def test_create_group_returns_consensus_group(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            group = monitor.create_group("g1", ["w1", "w2", "w3"])
        self.assertIsInstance(group, ConsensusGroup)

    def test_create_group_stores_group_id(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            group = monitor.create_group("batch-99", ["w1"])
        self.assertEqual(group.group_id, "batch-99")

    def test_create_group_stores_worker_ids(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            group = monitor.create_group("g1", ["w1", "w2"])
        self.assertEqual(group.worker_ids, ["w1", "w2"])

    def test_create_group_custom_threshold(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            group = monitor.create_group("g1", ["w1", "w2"], threshold=0.67)
        self.assertAlmostEqual(group.threshold, 0.67)

    def test_create_group_auto_subscribes_to_result_bus(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1", "w2", "w3"])
        # subscribe called once per worker
        self.assertEqual(self.mock_bus.subscribe.call_count, 3)
        subscribed_workers = {c[0][0] for c in self.mock_bus.subscribe.call_args_list}
        self.assertEqual(subscribed_workers, {"w1", "w2", "w3"})

    def test_create_group_subscribes_with_on_result_callback(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1"])
        _, callback = self.mock_bus.subscribe.call_args[0]
        self.assertEqual(callback, monitor.on_result)

    def test_create_group_builds_reverse_index(self):
        monitor = self._make_monitor()
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1", "w2"])
        self.assertEqual(monitor._worker_to_group["w1"], "g1")
        self.assertEqual(monitor._worker_to_group["w2"], "g1")


class TestOnResultNoConsensus(unittest.TestCase):
    """on_result() with insufficient results to reach consensus."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()
        self.monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g1", ["w1", "w2", "w3", "w4", "w5"])

    def test_single_success_no_consensus(self):
        result = _make_result("w1", success=True)
        reached = self.monitor.on_result(result)
        self.assertFalse(reached)

    def test_single_failure_no_consensus(self):
        result = _make_result("w1", success=False)
        reached = self.monitor.on_result(result)
        self.assertFalse(reached)

    def test_exact_50_percent_no_consensus(self):
        # 2 out of 4 workers succeed → exactly 50% → threshold NOT met (must be > 50%)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g_half", ["a", "b", "c", "d"], threshold=0.5)
        for wid in ["a", "b"]:
            self.monitor.on_result(_make_result(wid, success=True))
        status = self.monitor.get_group_status("g_half")
        self.assertFalse(status["consensus_reached"])

    def test_no_hatcher_terminate_before_consensus(self):
        self.monitor.on_result(_make_result("w1", success=True))
        self.hatcher.terminate.assert_not_called()

    def test_unknown_worker_ignored(self):
        result = _make_result("unknown-xyz", success=True)
        reached = self.monitor.on_result(result)
        self.assertFalse(reached)


class TestOnResultConsensusSuccess(unittest.TestCase):
    """on_result() reaching majority SUCCESS threshold (3/5 workers succeed)."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()
        self.monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g1", ["w1", "w2", "w3", "w4", "w5"])

    def test_third_success_triggers_consensus(self):
        for wid in ["w1", "w2"]:
            self.monitor.on_result(_make_result(wid, success=True))
        reached = self.monitor.on_result(_make_result("w3", success=True))
        self.assertTrue(reached)

    def test_consensus_reached_flag_set(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=True))
        status = self.monitor.get_group_status("g1")
        self.assertTrue(status["consensus_reached"])

    def test_consensus_result_captures_winning_result(self):
        for wid in ["w1", "w2"]:
            self.monitor.on_result(_make_result(wid, success=True))
        winning = _make_result("w3", success=True)
        self.monitor.on_result(winning)
        status = self.monitor.get_group_status("g1")
        self.assertIs(status["consensus_result"], winning)

    def test_lagging_workers_cancelled_via_hatcher(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=True))
        # w4 and w5 should have been terminated
        terminated_ids = {c[0][0] for c in self.hatcher.terminate.call_args_list}
        self.assertIn("w4", terminated_ids)
        self.assertIn("w5", terminated_ids)

    def test_terminate_called_with_consensus_reached_reason(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=True))
        for c in self.hatcher.terminate.call_args_list:
            self.assertEqual(c[0][1], "consensus_reached")

    def test_completed_workers_not_cancelled(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=True))
        terminated_ids = {c[0][0] for c in self.hatcher.terminate.call_args_list}
        self.assertNotIn("w1", terminated_ids)
        self.assertNotIn("w2", terminated_ids)
        self.assertNotIn("w3", terminated_ids)

    def test_on_result_returns_false_after_consensus_already_reached(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=True))
        # w4 arrives after consensus — should return False
        reached = self.monitor.on_result(_make_result("w4", success=True))
        self.assertFalse(reached)


class TestOnResultConsensusFailure(unittest.TestCase):
    """on_result() reaching majority FAILURE threshold."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()
        self.monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g1", ["w1", "w2", "w3", "w4", "w5"])

    def test_third_failure_triggers_consensus(self):
        for wid in ["w1", "w2"]:
            self.monitor.on_result(_make_result(wid, success=False))
        reached = self.monitor.on_result(_make_result("w3", success=False))
        self.assertTrue(reached)

    def test_failure_consensus_cancels_remaining_workers(self):
        for wid in ["w1", "w2", "w3"]:
            self.monitor.on_result(_make_result(wid, success=False))
        terminated_ids = {c[0][0] for c in self.hatcher.terminate.call_args_list}
        self.assertIn("w4", terminated_ids)
        self.assertIn("w5", terminated_ids)


class TestGetGroupStatus(unittest.TestCase):
    """get_group_status() before and after consensus."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()
        self.monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g1", ["w1", "w2", "w3"])

    def test_status_before_results(self):
        status = self.monitor.get_group_status("g1")
        self.assertEqual(status["total_workers"], 3)
        self.assertEqual(status["results_received"], 0)
        self.assertFalse(status["consensus_reached"])

    def test_status_after_one_result(self):
        self.monitor.on_result(_make_result("w1", success=True))
        status = self.monitor.get_group_status("g1")
        self.assertEqual(status["results_received"], 1)
        self.assertFalse(status["consensus_reached"])

    def test_status_after_consensus(self):
        for wid in ["w1", "w2"]:
            self.monitor.on_result(_make_result(wid, success=True))
        status = self.monitor.get_group_status("g1")
        self.assertTrue(status["consensus_reached"])
        self.assertEqual(status["cancelled_workers"], 1)

    def test_status_unknown_group_returns_empty_dict(self):
        status = self.monitor.get_group_status("no-such-group")
        self.assertEqual(status, {})

    def test_status_contains_threshold(self):
        status = self.monitor.get_group_status("g1")
        self.assertIn("threshold", status)
        self.assertAlmostEqual(status["threshold"], 0.5)


class TestRemoveGroup(unittest.TestCase):
    """remove_group() cleans up all state."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()
        self.monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            self.monitor.create_group("g1", ["w1", "w2"])

    def test_remove_group_clears_group(self):
        self.monitor.remove_group("g1")
        self.assertNotIn("g1", self.monitor._groups)

    def test_remove_group_clears_reverse_index(self):
        self.monitor.remove_group("g1")
        self.assertNotIn("w1", self.monitor._worker_to_group)
        self.assertNotIn("w2", self.monitor._worker_to_group)

    def test_remove_group_status_returns_empty(self):
        self.monitor.remove_group("g1")
        status = self.monitor.get_group_status("g1")
        self.assertEqual(status, {})

    def test_remove_nonexistent_group_no_error(self):
        # Should not raise
        self.monitor.remove_group("ghost-group")

    def test_on_result_after_remove_returns_false(self):
        self.monitor.remove_group("g1")
        reached = self.monitor.on_result(_make_result("w1", success=True))
        self.assertFalse(reached)


class TestEdgeCases(unittest.TestCase):
    """Edge cases: empty group, single worker, all workers complete."""

    def setUp(self):
        self.hatcher = MagicMock()
        self.mock_bus = _make_result_bus_mock()

    def test_empty_group_no_consensus(self):
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("empty", [])
        # No results → no consensus, no error
        status = monitor.get_group_status("empty")
        self.assertFalse(status["consensus_reached"])

    def test_single_worker_reaches_consensus_on_success(self):
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("solo", ["w1"])
        reached = monitor.on_result(_make_result("w1", success=True))
        self.assertTrue(reached)

    def test_single_worker_reaches_consensus_on_failure(self):
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("solo", ["w1"])
        reached = monitor.on_result(_make_result("w1", success=False))
        self.assertTrue(reached)

    def test_duplicate_result_from_same_worker_ignored(self):
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1", "w2", "w3", "w4", "w5"])
        # Send w1 twice — second should be ignored
        monitor.on_result(_make_result("w1", success=True))
        monitor.on_result(_make_result("w1", success=True))
        status = monitor.get_group_status("g1")
        self.assertEqual(status["results_received"], 1)

    def test_hatcher_keyerror_handled_gracefully(self):
        """terminate() raising KeyError should not abort the cancellation sweep."""
        self.hatcher.terminate.side_effect = KeyError("already gone")
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1", "w2", "w3"])
        # Should not raise
        for wid in ["w1", "w2"]:
            monitor.on_result(_make_result(wid, success=True))
        status = monitor.get_group_status("g1")
        self.assertTrue(status["consensus_reached"])

    def test_hatcher_generic_exception_handled_gracefully(self):
        """terminate() raising arbitrary exceptions should not propagate."""
        self.hatcher.terminate.side_effect = RuntimeError("bus error")
        monitor = ConsensusMonitor(hatcher=self.hatcher)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = self.mock_bus
            monitor.create_group("g1", ["w1", "w2", "w3"])
        for wid in ["w1", "w2"]:
            monitor.on_result(_make_result(wid, success=True))
        # consensus_reached but cancelled_workers count reflects what was attempted
        status = monitor.get_group_status("g1")
        self.assertTrue(status["consensus_reached"])


class TestThreadSafety(unittest.TestCase):
    """Concurrent on_result() calls must not corrupt state."""

    def test_concurrent_results_no_duplicate_consensus(self):
        """Only one thread should achieve consensus_reached=True."""
        hatcher = MagicMock()
        mock_bus = _make_result_bus_mock()
        monitor = ConsensusMonitor(hatcher=hatcher)
        workers = [f"w{i}" for i in range(10)]

        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = mock_bus
            monitor.create_group("g1", workers, threshold=0.5)

        consensus_results: list[bool] = []
        errors: list[Exception] = []

        def fire(wid: str) -> None:
            try:
                reached = monitor.on_result(_make_result(wid, success=True))
                if reached:
                    consensus_results.append(True)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=fire, args=(wid,)) for wid in workers]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5.0)

        self.assertEqual(errors, [], f"Errors during concurrent access: {errors}")
        # Exactly one thread should have returned True for consensus reached
        self.assertEqual(len(consensus_results), 1)

    def test_concurrent_create_and_on_result(self):
        """create_group and on_result running concurrently must not crash."""
        hatcher = MagicMock()
        mock_bus = _make_result_bus_mock()
        monitor = ConsensusMonitor(hatcher=hatcher)
        errors: list[Exception] = []

        def create_and_send(group_idx: int) -> None:
            try:
                gid = f"group-{group_idx}"
                workers = [f"g{group_idx}-w{j}" for j in range(3)]
                with patch(_BUS_PATCH_TARGET) as MockBus:
                    MockBus.get_instance.return_value = mock_bus
                    monitor.create_group(gid, workers)
                for wid in workers:
                    monitor.on_result(_make_result(wid, success=True))
                monitor.remove_group(gid)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=create_and_send, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10.0)

        self.assertEqual(errors, [], f"Errors during concurrent group lifecycle: {errors}")


class TestConsensusMonitorAPI(unittest.TestCase):
    """Tests for the threshold/max_agents API introduced in the rubric fix."""

    def test_threshold_keyword_accepted(self):
        """ConsensusMonitor(threshold=0.8) must not raise TypeError."""
        cm = ConsensusMonitor(threshold=0.8)
        self.assertAlmostEqual(cm.threshold, 0.8)

    def test_max_agents_keyword_accepted(self):
        """ConsensusMonitor(max_agents=3) must not raise TypeError."""
        cm = ConsensusMonitor(max_agents=3)
        self.assertEqual(cm.max_agents, 3)

    def test_threshold_and_max_agents_together(self):
        """ConsensusMonitor(threshold=0.8, max_agents=3) stores both values."""
        cm = ConsensusMonitor(threshold=0.8, max_agents=3)
        self.assertAlmostEqual(cm.threshold, 0.8)
        self.assertEqual(cm.max_agents, 3)

    def test_threshold_used_as_create_group_default(self):
        """threshold set at construction flows into create_group when not overridden."""
        mock_bus = _make_result_bus_mock()
        cm = ConsensusMonitor(threshold=0.9)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = mock_bus
            group = cm.create_group("g-api", ["w1", "w2", "w3"])
        self.assertAlmostEqual(group.threshold, 0.9)

    def test_create_group_explicit_threshold_overrides_instance(self):
        """Explicit threshold in create_group takes precedence over self.threshold."""
        mock_bus = _make_result_bus_mock()
        cm = ConsensusMonitor(threshold=0.9)
        with patch(_BUS_PATCH_TARGET) as MockBus:
            MockBus.get_instance.return_value = mock_bus
            group = cm.create_group("g-api2", ["w1"], threshold=0.6)
        self.assertAlmostEqual(group.threshold, 0.6)

    def test_default_threshold(self):
        """Default threshold is 0.5 for backward compatibility."""
        cm = ConsensusMonitor()
        self.assertAlmostEqual(cm.threshold, 0.5)

    def test_default_max_agents(self):
        """Default max_agents is 10."""
        cm = ConsensusMonitor()
        self.assertEqual(cm.max_agents, 10)


if __name__ == "__main__":
    unittest.main()
