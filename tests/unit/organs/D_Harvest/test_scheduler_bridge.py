from __future__ import annotations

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
# Test Scheduler Bridge ≡ Test
# 内涵 ≝ {Test, Scheduler, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSchedulerBridge)}
# 功能 ⊢ {Test_Scheduler, Scheduler_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

import sqlite3
from types import SimpleNamespace

import pytest

from organs.D_Harvest.scheduler.bridge import HarvestSchedulerBridge


def _bridge() -> HarvestSchedulerBridge:
    return HarvestSchedulerBridge(
        d_harvest_orchestrator=object(),
        enable_governance_sync=False,
        enable_memory_sync=False,
    )


def _result(*, success: bool = True, items_count: int = 3) -> SimpleNamespace:
    return SimpleNamespace(success=success, items_count=items_count)


class TestSyncHarvestResult:
    @pytest.mark.asyncio
    async def test_returns_true_when_memory_sync_succeeds_after_governance_failure(self):
        bridge = _bridge()
        bridge.enable_governance_sync = True
        bridge.enable_memory_sync = True
        bridge._gov_scheduler = object()
        bridge._mem_scheduler = object()

        async def _bad_governance(*args):
            raise RuntimeError("governance unavailable")

        async def _good_memory(*args):
            return None

        bridge._sync_to_governance = _bad_governance
        bridge._sync_to_memory = _good_memory

        synced = await bridge.sync_harvest_result("source-1", _result())

        assert synced is True

    @pytest.mark.asyncio
    async def test_returns_false_when_only_enabled_sync_path_fails(self):
        bridge = _bridge()
        bridge.enable_memory_sync = True
        bridge._mem_scheduler = object()

        async def _bad_memory(*args):
            raise OSError("memory unavailable")

        bridge._sync_to_memory = _bad_memory

        synced = await bridge.sync_harvest_result("source-1", _result())

        assert synced is False


class TestInternalSyncBoundaries:
    @pytest.mark.asyncio
    async def test_sync_to_governance_reraises_sqlite_error(self):
        bridge = _bridge()
        bridge._gov_scheduler = SimpleNamespace(
            search=lambda source_id: (_ for _ in ()).throw(sqlite3.OperationalError("db busy"))
        )

        with pytest.raises(sqlite3.OperationalError, match="db busy"):
            await bridge._sync_to_governance("source-1", _result())

    @pytest.mark.asyncio
    async def test_sync_to_memory_reraises_runtime_error(self):
        bridge = _bridge()
        bridge._mem_scheduler = SimpleNamespace(
            trigger_harvest=lambda: (_ for _ in ()).throw(RuntimeError("harvest failed"))
        )

        with pytest.raises(RuntimeError, match="harvest failed"):
            await bridge._sync_to_memory("source-1", _result())


class TestStatusQueries:
    @pytest.mark.asyncio
    async def test_get_cross_domain_freshness_swallows_scheduler_errors(self):
        bridge = _bridge()
        bridge._gov_scheduler = SimpleNamespace(
            search=lambda source_id: (_ for _ in ()).throw(RuntimeError("search failed"))
        )
        bridge._mem_scheduler = SimpleNamespace(
            get_status=lambda: (_ for _ in ()).throw(OSError("status failed"))
        )

        freshness = await bridge.get_cross_domain_freshness("source-1")

        assert freshness["source_id"] == "source-1"
        assert freshness["governance"] is None
        assert freshness["memory"] is None

    @pytest.mark.asyncio
    async def test_schedule_periodic_sync_returns_empty_on_runtime_error(self):
        bridge = _bridge()
        bridge._gov_scheduler = SimpleNamespace(
            schedule=lambda **kwargs: (_ for _ in ()).throw(RuntimeError("schedule failed"))
        )

        task_id = await bridge.schedule_periodic_sync(interval_hours=1.0)

        assert task_id == ""
