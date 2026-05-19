from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for PossessionMultiSession — concurrent role-session management
  with priority conflict resolution and resource isolation.
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Possession Multi Session ≡ Test
# 内涵 ≝ {Test, Possession, Multi, Session}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestPossessionMultiSession)}
# 功能 ⊢ {Test_Possession, Possession_Multi, Multi_Init}
# =============================================================================



import threading
import time
import unittest

from organs.D_Execution.organs.engine.possession_multi_session import (
    PossessionMultiSession,
    PossessionSession,
    SessionPriority,
)

# ─── Helpers ──────────────────────────────────────────────────────────────


def _mgr() -> PossessionMultiSession:
    """Fresh manager instance for each test."""
    return PossessionMultiSession()


# ─── Test classes ─────────────────────────────────────────────────────────


class TestSessionPriorityEnum(unittest.TestCase):
    """Validate SessionPriority ordering semantics."""

    def test_priority_ordering(self) -> None:
        self.assertLess(SessionPriority.LOW, SessionPriority.NORMAL)
        self.assertLess(SessionPriority.NORMAL, SessionPriority.HIGH)
        self.assertLess(SessionPriority.HIGH, SessionPriority.CRITICAL)

    def test_priority_int_values(self) -> None:
        self.assertEqual(int(SessionPriority.LOW), 0)
        self.assertEqual(int(SessionPriority.CRITICAL), 3)


class TestCreateSession(unittest.TestCase):
    """Tests for create_session()."""

    def setUp(self) -> None:
        self.mgr = _mgr()

    def test_create_returns_session(self) -> None:
        s = self.mgr.create_session("s1", "analyst")
        self.assertIsInstance(s, PossessionSession)
        self.assertEqual(s.session_id, "s1")
        self.assertEqual(s.role_id, "analyst")

    def test_create_default_priority_is_normal(self) -> None:
        s = self.mgr.create_session("s1", "analyst")
        self.assertEqual(s.priority, SessionPriority.NORMAL)

    def test_create_with_explicit_priority(self) -> None:
        s = self.mgr.create_session("s1", "admin", SessionPriority.CRITICAL)
        self.assertEqual(s.priority, SessionPriority.CRITICAL)

    def test_create_with_resource_quota(self) -> None:
        quota = {"gpu": 2, "mem_gb": 16}
        s = self.mgr.create_session("s1", "r1", resource_quota=quota)
        self.assertEqual(s.resource_quota, quota)

    def test_create_isolated_session(self) -> None:
        s = self.mgr.create_session("s1", "r1", isolated=True)
        self.assertTrue(s.isolated)

    def test_create_duplicate_raises(self) -> None:
        self.mgr.create_session("s1", "r1")
        with self.assertRaises(ValueError):
            self.mgr.create_session("s1", "r2")


class TestDestroySession(unittest.TestCase):
    """Tests for destroy_session()."""

    def setUp(self) -> None:
        self.mgr = _mgr()

    def test_destroy_existing(self) -> None:
        self.mgr.create_session("s1", "r1")
        self.mgr.destroy_session("s1")
        self.assertIsNone(self.mgr.get_session("s1"))

    def test_destroy_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.mgr.destroy_session("nope")

    def test_destroy_active_clears_active(self) -> None:
        self.mgr.create_session("s1", "r1")
        self.mgr.switch_session("s1")
        self.mgr.destroy_session("s1")
        self.assertIsNone(self.mgr.get_active())


class TestGetSession(unittest.TestCase):
    """Tests for get_session()."""

    def test_returns_none_for_missing(self) -> None:
        mgr = _mgr()
        self.assertIsNone(mgr.get_session("ghost"))

    def test_returns_session_for_existing(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r1")
        s = mgr.get_session("s1")
        self.assertIsNotNone(s)
        self.assertEqual(s.session_id, "s1")


class TestListSessions(unittest.TestCase):
    """Tests for list_sessions()."""

    def test_empty(self) -> None:
        self.assertEqual(_mgr().list_sessions(), [])

    def test_returns_all(self) -> None:
        mgr = _mgr()
        mgr.create_session("a", "r1")
        mgr.create_session("b", "r2")
        ids = {s.session_id for s in mgr.list_sessions()}
        self.assertEqual(ids, {"a", "b"})


class TestGetActiveSessions(unittest.TestCase):
    """Tests for get_active_sessions() ordering."""

    def test_ordered_by_priority_desc(self) -> None:
        mgr = _mgr()
        mgr.create_session("low", "r", SessionPriority.LOW)
        mgr.create_session("high", "r", SessionPriority.HIGH)
        mgr.create_session("crit", "r", SessionPriority.CRITICAL)
        ordered = mgr.get_active_sessions()
        self.assertEqual(ordered[0].session_id, "crit")
        self.assertEqual(ordered[-1].session_id, "low")

    def test_same_priority_ordered_by_last_active_desc(self) -> None:
        mgr = _mgr()
        s1 = mgr.create_session("s1", "r")
        s1.last_active = 100.0
        s2 = mgr.create_session("s2", "r")
        s2.last_active = 200.0
        ordered = mgr.get_active_sessions()
        self.assertEqual(ordered[0].session_id, "s2")


class TestControllerWorkerTopology(unittest.TestCase):
    """Tests for controller/worker binding semantics."""

    def test_bind_controller_worker(self) -> None:
        mgr = _mgr()
        mgr.create_session("controller", "cockpit", SessionPriority.CRITICAL)
        mgr.create_session("worker-a", "assistant")
        mgr.bind_controller_worker("controller", "worker-a")

        controller = mgr.get_session("controller")
        worker = mgr.get_session("worker-a")

        self.assertIsNotNone(controller)
        self.assertIsNotNone(worker)
        self.assertEqual(worker.controller_session_id, "controller")
        self.assertEqual(controller.worker_session_ids, ["worker-a"])
        self.assertEqual(mgr.get_controller_session("worker-a").session_id, "controller")
        self.assertEqual([s.session_id for s in mgr.get_worker_sessions("controller")], ["worker-a"])

    def test_rebind_worker_moves_between_controllers(self) -> None:
        mgr = _mgr()
        mgr.create_session("controller-a", "cockpit", SessionPriority.CRITICAL)
        mgr.create_session("controller-b", "cockpit", SessionPriority.HIGH)
        mgr.create_session("worker-a", "assistant")

        mgr.bind_controller_worker("controller-a", "worker-a")
        mgr.bind_controller_worker("controller-b", "worker-a")

        self.assertEqual(mgr.get_session("worker-a").controller_session_id, "controller-b")
        self.assertEqual(mgr.get_session("controller-a").worker_session_ids, [])
        self.assertEqual(mgr.get_session("controller-b").worker_session_ids, ["worker-a"])

    def test_destroy_controller_clears_worker_links(self) -> None:
        mgr = _mgr()
        mgr.create_session("controller", "cockpit", SessionPriority.CRITICAL)
        mgr.create_session("worker-a", "assistant")
        mgr.create_session("worker-b", "assistant")

        mgr.bind_controller_worker("controller", "worker-a")
        mgr.bind_controller_worker("controller", "worker-b")
        mgr.destroy_session("controller")

        self.assertIsNone(mgr.get_controller_session("worker-a"))
        self.assertIsNone(mgr.get_controller_session("worker-b"))
        self.assertEqual(mgr.get_session("worker-a").controller_session_id, "")
        self.assertEqual(mgr.get_session("worker-b").controller_session_id, "")


class TestSwitchSession(unittest.TestCase):
    """Tests for switch_session() and get_active()."""

    def test_switch_sets_active(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r1")
        mgr.switch_session("s1")
        self.assertEqual(mgr.get_active(), "s1")

    def test_switch_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            _mgr().switch_session("nope")

    def test_switch_updates_last_active(self) -> None:
        mgr = _mgr()
        s = mgr.create_session("s1", "r1")
        old = s.last_active
        time.sleep(0.01)
        mgr.switch_session("s1")
        self.assertGreater(s.last_active, old)


class TestResolveConflict(unittest.TestCase):
    """Tests for resolve_conflict()."""

    def test_higher_priority_wins(self) -> None:
        mgr = _mgr()
        mgr.create_session("lo", "r", SessionPriority.LOW)
        mgr.create_session("hi", "r", SessionPriority.HIGH)
        self.assertEqual(mgr.resolve_conflict("lo", "hi"), "hi")

    def test_same_priority_older_wins(self) -> None:
        mgr = _mgr()
        s1 = mgr.create_session("s1", "r")
        s1.created_at = 1000.0
        s2 = mgr.create_session("s2", "r")
        s2.created_at = 2000.0
        self.assertEqual(mgr.resolve_conflict("s1", "s2"), "s1")

    def test_missing_session_raises(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r")
        with self.assertRaises(KeyError):
            mgr.resolve_conflict("s1", "ghost")


class TestResourceIsolation(unittest.TestCase):
    """Tests for check_resource_isolation()."""

    def test_non_isolated_always_true(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r", resource_quota={"gpu": 1})
        self.assertTrue(mgr.check_resource_isolation("s1"))

    def test_isolated_no_overlap(self) -> None:
        mgr = _mgr()
        mgr.create_session("a", "r", resource_quota={"gpu": 1}, isolated=True)
        mgr.create_session("b", "r", resource_quota={"tpu": 1}, isolated=True)
        self.assertTrue(mgr.check_resource_isolation("a"))

    def test_isolated_overlap_detected(self) -> None:
        mgr = _mgr()
        mgr.create_session("a", "r", resource_quota={"gpu": 1}, isolated=True)
        mgr.create_session("b", "r", resource_quota={"gpu": 2}, isolated=True)
        self.assertFalse(mgr.check_resource_isolation("a"))

    def test_isolated_empty_quota_is_ok(self) -> None:
        mgr = _mgr()
        mgr.create_session("a", "r", resource_quota={}, isolated=True)
        mgr.create_session("b", "r", resource_quota={"gpu": 1}, isolated=True)
        self.assertTrue(mgr.check_resource_isolation("a"))

    def test_missing_session_raises(self) -> None:
        with self.assertRaises(KeyError):
            _mgr().check_resource_isolation("ghost")


class TestUpdateActivity(unittest.TestCase):
    """Tests for update_activity()."""

    def test_refreshes_last_active(self) -> None:
        mgr = _mgr()
        s = mgr.create_session("s1", "r")
        old = s.last_active
        time.sleep(0.01)
        mgr.update_activity("s1")
        self.assertGreater(s.last_active, old)

    def test_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            _mgr().update_activity("ghost")


class TestSetPriority(unittest.TestCase):
    """Tests for set_priority()."""

    def test_changes_priority(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r", SessionPriority.LOW)
        mgr.set_priority("s1", SessionPriority.CRITICAL)
        self.assertEqual(mgr.get_session("s1").priority, SessionPriority.CRITICAL)

    def test_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            _mgr().set_priority("ghost", SessionPriority.HIGH)


class TestGetSessionStats(unittest.TestCase):
    """Tests for get_session_stats()."""

    def test_empty_stats(self) -> None:
        stats = _mgr().get_session_stats()
        self.assertEqual(stats["total"], 0)
        self.assertIsNone(stats["active"])

    def test_counts_per_priority(self) -> None:
        mgr = _mgr()
        mgr.create_session("a", "r", SessionPriority.HIGH)
        mgr.create_session("b", "r", SessionPriority.HIGH)
        mgr.create_session("c", "r", SessionPriority.LOW)
        stats = mgr.get_session_stats()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["counts_per_priority"]["HIGH"], 2)
        self.assertEqual(stats["counts_per_priority"]["LOW"], 1)

    def test_active_in_stats(self) -> None:
        mgr = _mgr()
        mgr.create_session("s1", "r")
        mgr.switch_session("s1")
        self.assertEqual(mgr.get_session_stats()["active"], "s1")


class TestThreadSafety(unittest.TestCase):
    """Concurrent access must not corrupt state."""

    def test_parallel_creates(self) -> None:
        mgr = _mgr()
        errors: list[str] = []

        def _create(idx: int) -> None:
            try:
                mgr.create_session(f"s{idx}", "r")
            except (ValueError, RuntimeError) as exc:
                errors.append(str(exc))

        threads = [threading.Thread(target=_create, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)
        self.assertEqual(len(mgr.list_sessions()), 20)


if __name__ == "__main__":
    unittest.main()
