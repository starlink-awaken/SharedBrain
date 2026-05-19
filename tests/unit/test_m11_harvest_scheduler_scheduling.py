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
# Test M11 Harvest Scheduler Scheduling ≡ Test
# 内涵 ≝ {Test, M11, Harvest, Scheduler, Scheduling}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM11HarvestSchedulerScheduling)}
# 功能 ⊢ {Test_M11, M11_Harvest, Harvest_Init}
# =============================================================================

"""
tests/unit/test_m11_harvest_scheduler_scheduling.py

Tests for HarvestScheduler cron-scheduling methods (M11):
  - schedule()
  - get_scheduled_tasks()
  - run_due_tasks()
  - disable_task()
  - enable_task()
"""


from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Governance.organs.harvest_scheduler import HarvestScheduler

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def scheduler(tmp_path):
    db = str(tmp_path / "sched_test.db")
    return HarvestScheduler(db_path=db)


class UnsupportedScheduledHarvestError(RuntimeError):
    """Custom exception proving run_due_tasks does not swallow unknown failures."""


# ---------------------------------------------------------------------------
# schedule() tests
# ---------------------------------------------------------------------------


def test_m11_schedule_returns_dict(scheduler):
    result = scheduler.schedule("Daily ADR harvest", "adrs", 24.0)
    assert isinstance(result, dict)


def test_m11_schedule_dict_has_required_keys(scheduler):
    result = scheduler.schedule("Daily ADR harvest", "adrs", 24.0)
    assert {"id", "name", "target", "interval_hours", "next_run_at"} <= result.keys()


def test_m11_schedule_id_is_hex_string(scheduler):
    result = scheduler.schedule("Test Task", "adrs", 1.0)
    task_id = result["id"]
    assert isinstance(task_id, str)
    assert len(task_id) == 32  # uuid4().hex is 32 hex chars
    int(task_id, 16)  # must be valid hex — raises ValueError if not


def test_m11_schedule_next_run_at_is_in_future(scheduler):
    now = datetime.now(UTC)
    result = scheduler.schedule("Hourly retro harvest", "retrospectives", 1.0)
    next_run = datetime.fromisoformat(result["next_run_at"])
    if next_run.tzinfo is None:
        next_run = next_run.replace(tzinfo=UTC)
    assert next_run > now


def test_m11_schedule_next_run_at_offset_matches_interval(scheduler):
    """next_run_at should be ~interval_hours ahead of now."""
    interval = 6.0
    before = datetime.now(UTC)
    result = scheduler.schedule("Six-hour harvest", "adrs", interval)
    after = datetime.now(UTC)

    next_run = datetime.fromisoformat(result["next_run_at"])
    if next_run.tzinfo is None:
        next_run = next_run.replace(tzinfo=UTC)

    expected_low = before + timedelta(hours=interval) - timedelta(seconds=5)
    expected_high = after + timedelta(hours=interval) + timedelta(seconds=5)
    assert expected_low <= next_run <= expected_high


def test_m11_schedule_stores_correct_name_and_target(scheduler):
    result = scheduler.schedule("My Task", "retrospectives", 12.0)
    assert result["name"] == "My Task"
    assert result["target"] == "retrospectives"
    assert result["interval_hours"] == 12.0


def test_m11_schedule_multiple_tasks_have_unique_ids(scheduler):
    r1 = scheduler.schedule("Task A", "adrs", 1.0)
    r2 = scheduler.schedule("Task B", "adrs", 2.0)
    assert r1["id"] != r2["id"]


def test_m11_schedule_persists_to_db(tmp_path):
    db = str(tmp_path / "persist_sched.db")
    s1 = HarvestScheduler(db_path=db)
    result = s1.schedule("Persistent Task", "adrs", 8.0)

    s2 = HarvestScheduler(db_path=db)
    tasks = s2.get_scheduled_tasks()
    assert any(t["id"] == result["id"] for t in tasks)


# ---------------------------------------------------------------------------
# get_scheduled_tasks() tests
# ---------------------------------------------------------------------------


def test_m11_get_scheduled_tasks_empty_initially(scheduler):
    tasks = scheduler.get_scheduled_tasks()
    assert tasks == []


def test_m11_get_scheduled_tasks_returns_registered_task(scheduler):
    scheduler.schedule("ADR daily", "adrs", 24.0)
    tasks = scheduler.get_scheduled_tasks()
    assert len(tasks) == 1
    assert tasks[0]["name"] == "ADR daily"


def test_m11_get_scheduled_tasks_overdue_false_for_future(scheduler):
    scheduler.schedule("Future Task", "adrs", 24.0)
    tasks = scheduler.get_scheduled_tasks()
    assert tasks[0]["overdue"] is False


def test_m11_get_scheduled_tasks_overdue_true_for_past(scheduler):
    """Manually insert a task whose next_run_at is in the past."""
    import uuid

    task_id = uuid.uuid4().hex
    past = (datetime.now(UTC) - timedelta(hours=2)).isoformat()
    now = datetime.now(UTC).isoformat()
    with scheduler._lock, scheduler._connect() as conn:
        conn.execute(
            """
            INSERT INTO scheduled_harvests
                (id, name, target, interval_hours, last_run_at, next_run_at, enabled, created_at)
            VALUES (?, 'Overdue Task', 'adrs', 1.0, NULL, ?, 1, ?)
            """,
            (task_id, past, now),
        )
        conn.commit()

    tasks = scheduler.get_scheduled_tasks()
    overdue_task = next(t for t in tasks if t["id"] == task_id)
    assert overdue_task["overdue"] is True


def test_m11_get_scheduled_tasks_enabled_flag_present(scheduler):
    scheduler.schedule("Flag Check", "adrs", 1.0)
    tasks = scheduler.get_scheduled_tasks()
    assert "enabled" in tasks[0]
    assert tasks[0]["enabled"] is True


def test_m11_get_scheduled_tasks_multiple_tasks(scheduler):
    scheduler.schedule("Task 1", "adrs", 1.0)
    scheduler.schedule("Task 2", "retrospectives", 2.0)
    scheduler.schedule("Task 3", "adrs", 3.0)
    tasks = scheduler.get_scheduled_tasks()
    assert len(tasks) == 3


# ---------------------------------------------------------------------------
# run_due_tasks() tests
# ---------------------------------------------------------------------------


def _insert_due_task(
    scheduler: HarvestScheduler, *, target: str = "adrs", hours_overdue: float = 1.0
) -> str:
    """Insert a task that is already past its next_run_at."""
    import uuid

    task_id = uuid.uuid4().hex
    past = (datetime.now(UTC) - timedelta(hours=hours_overdue)).isoformat()
    now = datetime.now(UTC).isoformat()
    with scheduler._lock, scheduler._connect() as conn:
        conn.execute(
            """
            INSERT INTO scheduled_harvests
                (id, name, target, interval_hours, last_run_at, next_run_at, enabled, created_at)
            VALUES (?, 'Due Task', ?, 1.0, NULL, ?, 1, ?)
            """,
            (task_id, target, past, now),
        )
        conn.commit()
    return task_id


def test_m11_run_due_tasks_returns_list(scheduler):
    result = scheduler.run_due_tasks()
    assert isinstance(result, list)


def test_m11_run_due_tasks_empty_when_no_due_tasks(scheduler):
    scheduler.schedule("Future only", "adrs", 24.0)
    result = scheduler.run_due_tasks()
    assert result == []


def test_m11_run_due_tasks_executes_overdue_task(scheduler):
    task_id = _insert_due_task(scheduler, target="adrs")
    with patch.object(scheduler, "harvest_adrs", return_value=[]) as mock_harvest:
        result = scheduler.run_due_tasks()

    assert len(result) == 1
    assert result[0]["task_id"] == task_id
    mock_harvest.assert_called_once()


def test_m11_run_due_tasks_calls_harvest_retrospectives_for_retro_target(scheduler):
    _insert_due_task(scheduler, target="retrospectives")
    with patch.object(scheduler, "harvest_retrospectives", return_value=[]) as mock_harvest:
        scheduler.run_due_tasks()

    mock_harvest.assert_called_once()


def test_m11_run_due_tasks_result_has_required_keys(scheduler):
    _insert_due_task(scheduler, target="adrs")
    with patch.object(scheduler, "harvest_adrs", return_value=[]):
        result = scheduler.run_due_tasks()

    assert {"task_id", "name", "entries_harvested", "ran_at"} <= result[0].keys()


def test_m11_run_due_tasks_entries_harvested_count(scheduler):
    _insert_due_task(scheduler, target="adrs")
    fake_entries = [MagicMock(), MagicMock(), MagicMock()]
    with patch.object(scheduler, "harvest_adrs", return_value=fake_entries):
        result = scheduler.run_due_tasks()

    assert result[0]["entries_harvested"] == 3


def test_m11_run_due_tasks_updates_last_run_at(scheduler):
    task_id = _insert_due_task(scheduler, target="adrs")
    with patch.object(scheduler, "harvest_adrs", return_value=[]):
        scheduler.run_due_tasks()

    tasks = scheduler.get_scheduled_tasks()
    task = next(t for t in tasks if t["id"] == task_id)
    assert task["last_run_at"] is not None


def test_m11_run_due_tasks_updates_next_run_at_to_future(scheduler):
    task_id = _insert_due_task(scheduler, target="adrs", hours_overdue=2.0)
    with patch.object(scheduler, "harvest_adrs", return_value=[]):
        scheduler.run_due_tasks()

    tasks = scheduler.get_scheduled_tasks()
    task = next(t for t in tasks if t["id"] == task_id)
    # After running, next_run_at must be in the future and overdue must be False
    assert task["overdue"] is False


def test_m11_run_due_tasks_skips_disabled_tasks(scheduler):
    task_id = _insert_due_task(scheduler, target="adrs")
    scheduler.disable_task(task_id)
    with patch.object(scheduler, "harvest_adrs", return_value=[]) as mock_harvest:
        result = scheduler.run_due_tasks()

    assert result == []
    mock_harvest.assert_not_called()


def test_m11_run_due_tasks_handles_unknown_target_gracefully(scheduler):
    _insert_due_task(scheduler, target="unknown_domain")
    # Should not raise — graceful degradation
    result = scheduler.run_due_tasks()
    assert len(result) == 1
    assert result[0]["entries_harvested"] == 0


def test_m11_run_due_tasks_handles_harvest_exception_gracefully(scheduler):
    _insert_due_task(scheduler, target="adrs")
    with patch.object(scheduler, "harvest_adrs", side_effect=RuntimeError("DB gone")):
        result = scheduler.run_due_tasks()

    assert len(result) == 1
    assert result[0]["entries_harvested"] == 0


def test_m11_run_due_tasks_handles_external_harvest_exception_gracefully(scheduler):
    _insert_due_task(scheduler, target="external_harvest")
    with patch.object(
        scheduler,
        "harvest_external_sources",
        side_effect=RuntimeError("external harvest offline"),
    ):
        result = scheduler.run_due_tasks()

    assert len(result) == 1
    assert result[0]["entries_harvested"] == 0


@pytest.mark.parametrize(
    ("target", "method_name"),
    [
        ("adrs", "harvest_adrs"),
        ("retrospectives", "harvest_retrospectives"),
        ("external_harvest", "harvest_external_sources"),
    ],
)
def test_m11_run_due_tasks_propagates_unsupported_harvest_exceptions(
    scheduler,
    target: str,
    method_name: str,
):
    _insert_due_task(scheduler, target=target)

    with patch.object(
        scheduler,
        method_name,
        side_effect=UnsupportedScheduledHarvestError(f"{target} unsupported"),
    ):
        with pytest.raises(UnsupportedScheduledHarvestError, match=f"{target} unsupported"):
            scheduler.run_due_tasks()


@pytest.mark.parametrize(
    ("method_name", "harvest_method"),
    [
        ("harvest_and_evolve", "harvest_retrospectives"),
        ("harvest_and_evolve_adrs", "harvest_adrs"),
    ],
)
def test_m11_runtime_import_exposes_evolution_methods(
    scheduler,
    method_name: str,
    harvest_method: str,
):
    with patch.object(scheduler, harvest_method, return_value=[]):
        result = getattr(scheduler, method_name)(freshness_threshold=0.5)

    assert result == {"harvested": 0, "fresh": 0, "evolved": []}


# ---------------------------------------------------------------------------
# disable_task() / enable_task() tests
# ---------------------------------------------------------------------------


def test_m11_disable_task_returns_true_when_found(scheduler):
    result = scheduler.schedule("Toggle Task", "adrs", 1.0)
    assert scheduler.disable_task(result["id"]) is True


def test_m11_disable_task_returns_false_when_not_found(scheduler):
    assert scheduler.disable_task("nonexistent_id_xyz") is False


def test_m11_disable_task_sets_enabled_false(scheduler):
    result = scheduler.schedule("Disableable", "adrs", 1.0)
    scheduler.disable_task(result["id"])
    tasks = scheduler.get_scheduled_tasks()
    task = next(t for t in tasks if t["id"] == result["id"])
    assert task["enabled"] is False


def test_m11_enable_task_returns_true_when_found(scheduler):
    result = scheduler.schedule("Re-enable Task", "adrs", 1.0)
    scheduler.disable_task(result["id"])
    assert scheduler.enable_task(result["id"]) is True


def test_m11_enable_task_returns_false_when_not_found(scheduler):
    assert scheduler.enable_task("nonexistent_id_xyz") is False


def test_m11_enable_task_sets_enabled_true(scheduler):
    result = scheduler.schedule("Toggle Back", "adrs", 1.0)
    scheduler.disable_task(result["id"])
    scheduler.enable_task(result["id"])
    tasks = scheduler.get_scheduled_tasks()
    task = next(t for t in tasks if t["id"] == result["id"])
    assert task["enabled"] is True


def test_m11_disable_then_enable_roundtrip(scheduler):
    result = scheduler.schedule("Roundtrip", "retrospectives", 12.0)
    task_id = result["id"]

    scheduler.disable_task(task_id)
    tasks = scheduler.get_scheduled_tasks()
    assert next(t for t in tasks if t["id"] == task_id)["enabled"] is False

    scheduler.enable_task(task_id)
    tasks = scheduler.get_scheduled_tasks()
    assert next(t for t in tasks if t["id"] == task_id)["enabled"] is True


def test_m11_harvest_external_sources_continues_without_knowledge_store(scheduler):
    fake_registry = MagicMock()
    fake_registry.list_sources.return_value = {"source-a": {}}

    class FakeOrchestrator:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        async def harvest_cycle(self, source_id):
            return SimpleNamespace(success=True, items_count=2, error=None)

    def _fake_import(name: str):
        mapping = {
            "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                HtmlContentExtractor=lambda: object()
            ),
            "organs.D_Harvest.orchestrator": SimpleNamespace(HarvestOrchestrator=FakeOrchestrator),
            "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
            "organs.D_Harvest.sources.registry": SimpleNamespace(
                SourceRegistry=lambda: fake_registry
            ),
            "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                KnowledgeStore=MagicMock(side_effect=RuntimeError("store unavailable"))
            ),
        }
        return mapping[name]

    with patch("importlib.import_module", side_effect=_fake_import):
        entries = scheduler.harvest_external_sources(source_ids=["source-a"])

    assert len(entries) == 1
    assert entries[0].source_id == "source-a"
    assert entries[0].source_type == "external_harvest"


def test_m11_harvest_external_sources_skips_failing_source_and_continues(scheduler):
    fake_registry = MagicMock()
    fake_registry.list_sources.return_value = {"source-a": {}, "source-b": {}}

    class FakeOrchestrator:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        async def harvest_cycle(self, source_id):
            if source_id == "source-a":
                raise RuntimeError("harvest failed")
            return SimpleNamespace(success=True, items_count=1, error=None)

    def _fake_import(name: str):
        mapping = {
            "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                HtmlContentExtractor=lambda: object()
            ),
            "organs.D_Harvest.orchestrator": SimpleNamespace(HarvestOrchestrator=FakeOrchestrator),
            "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
            "organs.D_Harvest.sources.registry": SimpleNamespace(
                SourceRegistry=lambda: fake_registry
            ),
            "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                KnowledgeStore=lambda: object()
            ),
        }
        return mapping[name]

    with patch("importlib.import_module", side_effect=_fake_import):
        entries = scheduler.harvest_external_sources(source_ids=["source-a", "source-b"])

    assert len(entries) == 1
    assert entries[0].source_id == "source-b"


def test_m11_harvest_external_sources_returns_empty_on_runtime_setup_failure(scheduler):
    def _fake_import(name: str):
        mapping = {
            "organs.D_Harvest.extractors.html_extractor": SimpleNamespace(
                HtmlContentExtractor=lambda: object()
            ),
            "organs.D_Harvest.orchestrator": SimpleNamespace(HarvestOrchestrator=lambda **_: None),
            "organs.D_Harvest.quality.gate": SimpleNamespace(QualityGate=lambda: object()),
            "organs.D_Harvest.sources.registry": SimpleNamespace(
                SourceRegistry=MagicMock(side_effect=RuntimeError("registry offline"))
            ),
            "organs.D_Harvest.storage.knowledge_store": SimpleNamespace(
                KnowledgeStore=lambda: object()
            ),
        }
        return mapping[name]

    with patch("importlib.import_module", side_effect=_fake_import):
        entries = scheduler.harvest_external_sources(source_ids=["source-a"])

    assert entries == []
