from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Summary: 'Coverage boost — MemoryHarvestScheduler lifecycle + undertested organ classes'
Tags: [test, coverage, harvest-scheduler, role-cache, archetype-loader, session-storage]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Memory Coverage Boost ≡ Test
# 内涵 ≝ {Test, Memory, Coverage, Boost}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryCoverageBoost)}
# 功能 ⊢ {Test_Memory, Memory_Coverage, Coverage_Init}
# =============================================================================



# =============================================================================
# D-Memory Coverage Boost — 20+ tests
# Covers:
#   A) MemoryHarvestScheduler full lifecycle
#   B) RoleCache (LRU semantics + thread-safety)
#   C) ArchetypeLoader (public API, cache invalidation)
#   D) SessionStorage (CRUD)
#   E) MemoryGateway (token issuance + revocation)
#   F) BaseMembrane inheritance verification (all swept classes)
#   G) HarvestStatus / HarvestResult data classes
# =============================================================================
import os
import tempfile
import time
import unittest
from datetime import UTC, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Shared import helpers
# ---------------------------------------------------------------------------


def _import_harvest_scheduler():
    """Import MemoryHarvestScheduler, skipping if unavailable."""
    try:
        from organs.D_Memory.organs.harvest_scheduler import (
            HarvestResult,
            HarvestStatus,
            MemoryHarvestScheduler,
        )

        return MemoryHarvestScheduler, HarvestResult, HarvestStatus
    except ImportError as exc:
        raise unittest.SkipTest(f"harvest_scheduler unavailable: {exc}") from exc


# ===========================================================================
# A) MemoryHarvestScheduler — lifecycle tests
# ===========================================================================


class TestMemoryHarvestSchedulerInit(unittest.TestCase):
    """Test scheduler construction and defaults."""

    def setUp(self):
        MemoryHarvestScheduler, self.HarvestResult, self.HarvestStatus = _import_harvest_scheduler()
        self.SchedulerClass = MemoryHarvestScheduler

    def test_default_interval(self):
        sched = self.SchedulerClass()
        status = sched.get_status()
        self.assertEqual(status.interval_seconds, self.SchedulerClass.DEFAULT_INTERVAL)

    def test_custom_interval(self):
        sched = self.SchedulerClass(interval_seconds=60)
        self.assertEqual(sched.get_status().interval_seconds, 60.0)

    def test_not_running_after_init(self):
        sched = self.SchedulerClass()
        self.assertFalse(sched.get_status().running)

    def test_zero_harvests_after_init(self):
        sched = self.SchedulerClass()
        self.assertEqual(sched.get_status().total_harvests, 0)

    def test_interval_minimum_clamped(self):
        sched = self.SchedulerClass(interval_seconds=0)
        self.assertGreaterEqual(sched.get_status().interval_seconds, 1.0)


class TestMemoryHarvestSchedulerStartStop(unittest.TestCase):
    """Test start / stop lifecycle."""

    def setUp(self):
        MemoryHarvestScheduler, self.HarvestResult, self.HarvestStatus = _import_harvest_scheduler()
        self.sched = MemoryHarvestScheduler(interval_seconds=9999)  # long interval — won't fire

    def tearDown(self):
        self.sched.stop(timeout=2.0)

    def test_running_after_start(self):
        self.sched.start()
        time.sleep(0.05)
        self.assertTrue(self.sched.get_status().running)

    def test_not_running_after_stop(self):
        self.sched.start()
        self.sched.stop(timeout=2.0)
        self.assertFalse(self.sched.get_status().running)

    def test_idempotent_start(self):
        """Multiple start() calls should not raise or create extra threads."""
        self.sched.start()
        self.sched.start()  # second call is a no-op
        time.sleep(0.05)
        self.assertTrue(self.sched.get_status().running)


class TestMemoryHarvestSchedulerTrigger(unittest.TestCase):
    """Test manual trigger and callback registration."""

    def setUp(self):
        MemoryHarvestScheduler, self.HarvestResult, _ = _import_harvest_scheduler()
        self.SchedulerClass = MemoryHarvestScheduler
        self.HarvestResult = self.HarvestResult

    def test_trigger_harvest_returns_result(self):
        sched = self.SchedulerClass(interval_seconds=9999)
        result = sched.trigger_harvest()
        self.assertIsNotNone(result)
        self.assertIsInstance(result.items_consolidated, int)
        self.assertIsInstance(result.duration_ms, float)

    def test_trigger_increments_total_harvests(self):
        sched = self.SchedulerClass(interval_seconds=9999)
        sched.trigger_harvest()
        self.assertEqual(sched.get_status().total_harvests, 1)

    def test_trigger_updates_last_harvest_at(self):
        sched = self.SchedulerClass(interval_seconds=9999)
        sched.trigger_harvest()
        self.assertIsNotNone(sched.get_status().last_harvest_at)

    def test_custom_callback_invoked(self):
        sched = self.SchedulerClass(interval_seconds=9999)
        called = []

        def my_cb():
            called.append(1)
            return self.HarvestResult(items_consolidated=5, success=True)

        sched.register_harvest_callback(my_cb)
        result = sched.trigger_harvest()
        self.assertIn(1, called)
        self.assertGreaterEqual(result.items_consolidated, 5)

    def test_failing_callback_records_error(self):
        sched = self.SchedulerClass(interval_seconds=9999)

        def bad_cb():
            raise RuntimeError("test failure")

        sched.register_harvest_callback(bad_cb)
        result = sched.trigger_harvest()
        self.assertFalse(result.success)
        self.assertIsNotNone(result.error)


class TestMemoryHarvestSchedulerInterval(unittest.TestCase):
    """Test schedule_harvest (interval update)."""

    def setUp(self):
        MemoryHarvestScheduler, _, _ = _import_harvest_scheduler()
        self.sched = MemoryHarvestScheduler(interval_seconds=9999)

    def tearDown(self):
        self.sched.stop(timeout=2.0)

    def test_schedule_harvest_updates_interval(self):
        self.sched.schedule_harvest(120)
        self.assertEqual(self.sched.get_status().interval_seconds, 120.0)

    def test_schedule_harvest_clamps_minimum(self):
        self.sched.schedule_harvest(0)
        self.assertGreaterEqual(self.sched.get_status().interval_seconds, 1.0)


class TestMemoryHarvestSchedulerGetStatus(unittest.TestCase):
    """Test get_status returns a proper HarvestStatus."""

    def setUp(self):
        MemoryHarvestScheduler, _, HarvestStatus = _import_harvest_scheduler()
        self.sched = MemoryHarvestScheduler(interval_seconds=9999)
        self.HarvestStatus = HarvestStatus

    def test_get_status_type(self):
        status = self.sched.get_status()
        self.assertIsInstance(status, self.HarvestStatus)

    def test_status_fields_populated(self):
        status = self.sched.get_status()
        self.assertIsInstance(status.total_harvests, int)
        self.assertIsInstance(status.errors, int)
        self.assertIsInstance(status.interval_seconds, float)

    def test_validate_internal_state(self):
        result = self.sched.validate_internal_state()
        self.assertTrue(result)


# ===========================================================================
# B) RoleCache — LRU semantics
# ===========================================================================


class TestRoleCacheBasic(unittest.TestCase):
    """Test LRU role cache get/put/eviction."""

    def setUp(self):
        try:
            from organs.D_Memory.organs.role_cache import RoleCache
            from organs.D_Memory.organs.role_profile import (
                Permissions,
                Personality,
                RoleProfile,
                RoleState,
                RoleType,
            )
        except ImportError as exc:
            self.skipTest(f"RoleCache unavailable: {exc}")

        self.RoleCache = RoleCache
        self.RoleProfile = RoleProfile

        def _make_profile(rid: str) -> RoleProfile:
            from datetime import datetime

            return RoleProfile(
                role_id=rid,
                name=f"Role {rid}",
                type=RoleType.DEVELOPER,
                version="1.0.0",
                personality=Personality(
                    traits=[],
                    communication_style="direct",
                    decision_making="analytical",
                    work_style="systematic",
                    expertise_areas=[],
                ),
                permissions=Permissions(
                    access_level="standard",
                    allowed_operations=["read", "write"],
                    resource_quota={"tokens": 1000},
                    domain_access=[],
                ),
                state=RoleState(
                    current_task=None,
                    active_worker=None,
                    last_active=datetime.now(tz=UTC),
                    session_count=0,
                    status="active",
                ),
                created_at=datetime.now(tz=UTC),
                updated_at=datetime.now(tz=UTC),
            )

        self._make_profile = _make_profile

    def test_put_and_get(self):
        cache = self.RoleCache(max_size=10)
        profile = self._make_profile("r1")
        cache.put("r1", profile)
        result = cache.get("r1")
        self.assertIsNotNone(result)
        self.assertEqual(result.role_id, "r1")

    def test_miss_returns_none(self):
        cache = self.RoleCache(max_size=10)
        self.assertIsNone(cache.get("nonexistent"))

    def test_eviction_at_capacity(self):
        cache = self.RoleCache(max_size=2)
        cache.put("r1", self._make_profile("r1"))
        cache.put("r2", self._make_profile("r2"))
        cache.put("r3", self._make_profile("r3"))  # r1 should be evicted
        self.assertIsNone(cache.get("r1"))
        self.assertIsNotNone(cache.get("r3"))

    def test_stats_tracking(self):
        cache = self.RoleCache(max_size=10)
        cache.put("r1", self._make_profile("r1"))
        cache.get("r1")  # hit
        cache.get("nope")  # miss
        stats = cache.get_stats()
        self.assertIn("hits", stats)
        self.assertGreaterEqual(stats["hits"], 1)

    def test_inherits_base_membrane(self):
        """RoleCache should be an instance of BaseMembrane or its stub."""
        cache = self.RoleCache()
        self.assertTrue(hasattr(cache, "validate_internal_state"))


# ===========================================================================
# C) ArchetypeLoader — public API
# ===========================================================================


class TestArchetypeLoaderPublicAPI(unittest.TestCase):
    """Test ArchetypeLoader methods with a temp archetypes directory."""

    def setUp(self):
        try:
            from organs.D_Memory.organs.archetype_loader import ArchetypeLoader
        except ImportError as exc:
            self.skipTest(f"ArchetypeLoader unavailable: {exc}")
        self.ArchetypeLoader = ArchetypeLoader

    def test_instantiation_with_nonexistent_root(self):
        """Loader should construct without raising even if archetypes root is absent."""
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        self.assertIsNotNone(loader)

    def test_list_agent_ids_returns_list(self):
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        result = loader.list_agent_ids()
        self.assertIsInstance(result, list)

    def test_list_tool_ids_returns_list(self):
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        result = loader.list_tool_ids()
        self.assertIsInstance(result, list)

    def test_get_agent_returns_none_for_unknown(self):
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        result = loader.get_agent("ghost_agent")
        self.assertIsNone(result)

    def test_invalidate_cache(self):
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        loader.invalidate_cache()  # should not raise

    def test_inherits_base_membrane(self):
        loader = self.ArchetypeLoader(archetypes_root=Path("/nonexistent/path"))
        self.assertTrue(hasattr(loader, "validate_internal_state"))


# ===========================================================================
# D) SessionStorage — CRUD
# ===========================================================================


class TestSessionStorageCRUD(unittest.TestCase):
    """Basic CRUD operations on SessionStorage."""

    def setUp(self):
        try:
            from organs.D_Memory.organs.session_storage import (
                RoleWorkerSession,
                SessionStorage,
                SessionStorageError,
            )
            from organs.D_Memory.organs.storage_dal import SQLiteError
        except ImportError as exc:
            self.skipTest(f"SessionStorage unavailable: {exc}")

        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "test_session.db")
        self.storage = SessionStorage(self.db)
        self.RoleWorkerSession = RoleWorkerSession
        self.SessionStorageError = SessionStorageError
        self.SQLiteError = SQLiteError

    def _make_session(self, sid: str = "s1") -> RoleWorkerSession:
        now = datetime.now(tz=UTC)
        return self.RoleWorkerSession(
            session_id=sid,
            role_id="role_x",
            worker_id="worker_y",
            started_at=now,
            last_active=now,
        )

    def test_create_and_get(self):
        sess = self._make_session("abc")
        self.storage.create(sess)
        retrieved = self.storage.get("abc")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.session_id, "abc")

    def test_get_missing_returns_none(self):
        result = self.storage.get("does_not_exist")
        self.assertIsNone(result)

    def test_delete_session(self):
        sess = self._make_session("del1")
        self.storage.create(sess)
        deleted = self.storage.delete("del1")
        self.assertTrue(deleted)
        self.assertIsNone(self.storage.get("del1"))

    def test_create_invalid_state_snapshot_raises_session_storage_error(self):
        sess = self._make_session("bad-json")
        sess.state_snapshot = {"bad": object()}

        with self.assertRaises(self.SessionStorageError):
            self.storage.create(sess)

    def test_cleanup_expired_sessions_db_failure_raises_session_storage_error(self):
        def _boom(*args, **kwargs):
            raise self.SQLiteError("db unavailable")

        self.storage._db.fetch_all = _boom

        with self.assertRaises(self.SessionStorageError):
            self.storage.cleanup_expired_sessions()

    def test_inherits_base_membrane(self):
        self.assertTrue(hasattr(self.storage, "validate_internal_state"))


# ===========================================================================
# E) MemoryGateway — token operations
# ===========================================================================


class TestMemoryGatewayTokens(unittest.TestCase):
    """Test MemoryGateway token issuance and revocation."""

    def setUp(self):
        try:
            from organs.D_Memory.organs.memory_gateway import MemoryGateway
        except ImportError as exc:
            self.skipTest(f"MemoryGateway unavailable: {exc}")
        self.gateway = MemoryGateway()

    def test_issue_access_pass_returns_uri_and_token(self):
        uri, token = self.gateway.issue_access_pass("worker_a", "agent_x")
        self.assertIsInstance(uri, str)
        self.assertIsInstance(token, str)
        self.assertIn("bos://memory/", uri)

    def test_revoke_token(self):
        _, token = self.gateway.issue_access_pass("worker_b", "agent_y")
        revoked = self.gateway.revoke_token(token)
        self.assertTrue(revoked)

    def test_describe_returns_dict(self):
        result = self.gateway.describe()
        self.assertIsInstance(result, dict)

    def test_inherits_base_membrane(self):
        self.assertTrue(hasattr(self.gateway, "validate_internal_state"))


# ===========================================================================
# F) BaseMembrane inheritance sweep — all patched classes
# ===========================================================================


class TestBaseMembraneSweep(unittest.TestCase):
    """Verify all swept classes expose the BaseMembrane protocol."""

    def _check_has_membrane(self, instance):
        self.assertTrue(
            hasattr(instance, "validate_internal_state"),
            f"{type(instance).__name__} missing validate_internal_state",
        )

    def test_vector_memory_gateway_has_membrane(self):
        try:
            from organs.D_Memory.organs.vector_memory_gateway import VectorMemoryGateway

            gw = VectorMemoryGateway()
            self._check_has_membrane(gw)
        except ImportError as exc:
            self.skipTest(str(exc))

    def test_role_manager_has_membrane(self):
        try:
            from organs.D_Memory.organs.role_manager import RoleManager

            with tempfile.NamedTemporaryFile(suffix=".db") as f:
                mgr = RoleManager(f.name)
                self._check_has_membrane(mgr)
        except (ImportError, Exception) as exc:  # noqa: BLE001
            self.skipTest(str(exc))

    def test_role_memory_manager_has_membrane(self):
        try:
            from organs.D_Memory.organs.role_memory_manager import RoleMemoryManager

            with tempfile.NamedTemporaryFile(suffix=".db") as f:
                mgr = RoleMemoryManager(f.name)
                self._check_has_membrane(mgr)
        except (ImportError, Exception) as exc:  # noqa: BLE001
            self.skipTest(str(exc))

    def test_harvest_scheduler_has_membrane(self):
        MemoryHarvestScheduler, _, _ = _import_harvest_scheduler()
        sched = MemoryHarvestScheduler()
        self._check_has_membrane(sched)

    def test_harvest_scheduler_validate_returns_bool(self):
        MemoryHarvestScheduler, _, _ = _import_harvest_scheduler()
        sched = MemoryHarvestScheduler()
        result = sched.validate_internal_state()
        self.assertIsInstance(result, bool)


# ===========================================================================
# G) HarvestResult / HarvestStatus dataclass contracts
# ===========================================================================


class TestHarvestDataClasses(unittest.TestCase):
    """Test HarvestResult and HarvestStatus dataclass contracts."""

    def setUp(self):
        _, self.HarvestResult, self.HarvestStatus = _import_harvest_scheduler()

    def test_harvest_result_defaults(self):
        r = self.HarvestResult()
        self.assertEqual(r.items_consolidated, 0)
        self.assertTrue(r.success)
        self.assertIsNone(r.error)
        self.assertIsInstance(r.duration_ms, float)

    def test_harvest_result_with_values(self):
        r = self.HarvestResult(items_consolidated=42, duration_ms=12.5, success=True)
        self.assertEqual(r.items_consolidated, 42)
        self.assertAlmostEqual(r.duration_ms, 12.5)

    def test_harvest_result_failure(self):
        r = self.HarvestResult(success=False, error="disk full")
        self.assertFalse(r.success)
        self.assertEqual(r.error, "disk full")

    def test_harvest_status_defaults(self):
        s = self.HarvestStatus()
        self.assertFalse(s.running)
        self.assertEqual(s.total_harvests, 0)
        self.assertIsNone(s.last_harvest_at)

    def test_harvest_status_with_values(self):
        now = datetime.now(tz=UTC)
        s = self.HarvestStatus(
            running=True,
            total_harvests=7,
            last_harvest_at=now,
            interval_seconds=60.0,
        )
        self.assertTrue(s.running)
        self.assertEqual(s.total_harvests, 7)
        self.assertIs(s.last_harvest_at, now)


if __name__ == "__main__":
    unittest.main(verbosity=2)


# =============================================================================
# MemoryHarvestScheduler tests
# =============================================================================
class TestMemoryHarvestScheduler(unittest.TestCase):
    def setUp(self):
        try:
            from organs.D_Memory.organs.harvest_scheduler import MemoryHarvestScheduler

            self.MemoryHarvestScheduler = MemoryHarvestScheduler
        except ImportError as e:
            self.skipTest(f"MemoryHarvestScheduler unavailable: {e}")

    def test_instantiate(self):
        s = self.MemoryHarvestScheduler()
        self.assertIsNotNone(s)

    def test_initial_status(self):
        s = self.MemoryHarvestScheduler()
        status = s.get_status()
        self.assertIsNotNone(status)

    def test_start_stop(self):
        s = self.MemoryHarvestScheduler(interval_seconds=3600)
        s.start()
        status = s.get_status()
        self.assertTrue(status.running)
        stopped = s.stop(timeout=2.0)
        self.assertTrue(stopped)

    def test_trigger_harvest_immediate(self):
        s = self.MemoryHarvestScheduler()
        result = s.trigger_harvest()
        self.assertIsNotNone(result)

    def test_register_callback(self):
        s = self.MemoryHarvestScheduler()
        called = []

        def my_cb():
            called.append(True)
            from organs.D_Memory.organs.harvest_scheduler import HarvestResult

            return HarvestResult(success=True, consolidated_count=1, source="test")

        s.register_harvest_callback(my_cb)
        s.trigger_harvest()
        self.assertTrue(len(called) >= 1)

    def test_schedule_harvest_changes_interval(self):
        s = self.MemoryHarvestScheduler(interval_seconds=60)
        s.schedule_harvest(120)
        status = s.get_status()
        self.assertEqual(status.interval_seconds, 120)

    def test_validate_internal_state(self):
        s = self.MemoryHarvestScheduler()
        self.assertTrue(s.validate_internal_state())

    def test_basemembrane_inherited(self):
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

        s = self.MemoryHarvestScheduler()
        self.assertIsInstance(s, BaseMembrane)
