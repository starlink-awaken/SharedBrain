from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [role, runtime, state, sqlite, unit-test]
---
"""

# =============================================================================
# tests/unit/test_m10_role_runtime_state.py
# Unit tests for SQLiteRoleStateStore — CRUD, dict API, interface compliance
# =============================================================================


import pytest

from organs.D_Memory.organs.role_runtime_state import RoleRuntimeState
from organs.D_Memory.organs.role_runtime_state_sqlite import SQLiteRoleStateStore

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def store(tmp_path) -> SQLiteRoleStateStore:  # type: ignore[type-arg]
    """Return a fresh SQLiteRoleStateStore backed by a temp database."""
    db = str(tmp_path / "test_role_state.db")
    return SQLiteRoleStateStore(db_path=db)


# ---------------------------------------------------------------------------
# Dict-based API
# ---------------------------------------------------------------------------


class TestSaveLoadDelete:
    def test_save_and_load_returns_same_dict(self, store: SQLiteRoleStateStore) -> None:
        state = {"role_id": "architect", "version": 1, "worker": "gpt-4"}
        assert store.save_state("architect", state) is True
        loaded = store.load_state("architect")
        assert loaded is not None
        assert loaded["worker"] == "gpt-4"
        assert loaded["version"] == 1

    def test_load_nonexistent_returns_none(self, store: SQLiteRoleStateStore) -> None:
        assert store.load_state("ghost-role") is None

    def test_delete_existing_returns_true(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("r1", {"x": 1})
        assert store.delete_state("r1") is True

    def test_delete_missing_returns_false(self, store: SQLiteRoleStateStore) -> None:
        assert store.delete_state("nobody") is False

    def test_save_upserts_on_conflict(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("r1", {"v": 1})
        store.save_state("r1", {"v": 2})
        assert store.load_state("r1")["v"] == 2  # type: ignore[index]


class TestListStates:
    def test_list_empty(self, store: SQLiteRoleStateStore) -> None:
        assert store.list_states() == []

    def test_list_multiple(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("beta", {})
        store.save_state("alpha", {})
        store.save_state("gamma", {})
        assert store.list_states() == ["alpha", "beta", "gamma"]

    def test_list_after_delete(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("r1", {})
        store.save_state("r2", {})
        store.delete_state("r1")
        assert store.list_states() == ["r2"]


class TestUpdateState:
    def test_update_merges_keys(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("r1", {"a": 1, "b": 2})
        result = store.update_state("r1", {"b": 99, "c": 3})
        assert result is True
        data = store.load_state("r1")
        assert data == {"a": 1, "b": 99, "c": 3}  # type: ignore[comparison-overlap]

    def test_update_missing_returns_false(self, store: SQLiteRoleStateStore) -> None:
        assert store.update_state("nobody", {"x": 1}) is False


class TestListByPattern:
    def test_pattern_match(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("worker-a", {})
        store.save_state("worker-b", {})
        store.save_state("exec-c", {})
        assert store.list_states_by_pattern("worker-%") == ["worker-a", "worker-b"]

    def test_pattern_no_match(self, store: SQLiteRoleStateStore) -> None:
        store.save_state("alpha", {})
        assert store.list_states_by_pattern("z%") == []


# ---------------------------------------------------------------------------
# RoleRuntimeStateStorage interface compliance
# ---------------------------------------------------------------------------


class TestInterfaceCompat:
    def test_save_and_get_role_runtime_state(self, store: SQLiteRoleStateStore) -> None:
        from datetime import datetime, timezone

        state = RoleRuntimeState(
            role_id="prime",
            current_worker="claude",
            current_task_id="task-007",
            session_id="sess-xyz",
            last_active=datetime.now(timezone.utc),
            version=3,
        )
        assert store.save(state) is True
        loaded = store.get("prime")
        assert loaded is not None
        assert loaded.role_id == "prime"
        assert loaded.current_worker == "claude"
        assert loaded.version == 3

    def test_get_missing_returns_none(self, store: SQLiteRoleStateStore) -> None:
        assert store.get("missing-role") is None

    def test_delete_via_interface(self, store: SQLiteRoleStateStore) -> None:
        from datetime import datetime, timezone

        state = RoleRuntimeState(role_id="tmp", last_active=datetime.now(timezone.utc))
        store.save(state)
        assert store.delete("tmp") is True
        assert store.get("tmp") is None

    def test_get_version_returns_int(self, store: SQLiteRoleStateStore) -> None:
        from datetime import datetime, timezone

        state = RoleRuntimeState(
            role_id="v-role",
            last_active=datetime.now(timezone.utc),
            version=7,
        )
        store.save(state)
        assert store.get_version("v-role") == 7

    def test_get_version_missing_returns_zero(self, store: SQLiteRoleStateStore) -> None:
        assert store.get_version("never-saved") == 0


# ---------------------------------------------------------------------------
# Thread-safety smoke test
# ---------------------------------------------------------------------------


class TestConcurrency:
    def test_concurrent_saves_no_data_loss(self, store: SQLiteRoleStateStore) -> None:
        import threading

        errors: list[Exception] = []

        def _write(role_id: str, value: int) -> None:
            try:
                store.save_state(role_id, {"value": value})
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_write, args=(f"r{i}", i)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors
        assert len(store.list_states()) == 20
