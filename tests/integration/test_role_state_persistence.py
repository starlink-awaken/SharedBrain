from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [role, runtime, state, sqlite, integration, persistence]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Role State Persistence ≡ Test
# 内涵 ≝ {Test, Role, State, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleStatePersistence)}
# 功能 ⊢ {Test_Role, Role_State, State_Init}
# =============================================================================


# =============================================================================
# tests/integration/test_role_state_persistence.py
# Integration tests — SQLite roundtrip, crash-recovery simulation
# =============================================================================

from datetime import UTC, datetime

import pytest

from organs.D_Memory.organs.role_runtime_state import RoleRuntimeState
from organs.D_Memory.organs.role_runtime_state_sqlite import SQLiteRoleStateStore

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def db_file(tmp_path):  # type: ignore[type-arg]
    """Return a temp DB path (not yet created)."""
    return str(tmp_path / "integration_role_state.db")


# ---------------------------------------------------------------------------
# SQLite roundtrip
# ---------------------------------------------------------------------------


class TestSQLiteRoundtrip:
    def test_dict_state_survives_new_instance(self, db_file: str) -> None:
        """State written in one process survives a fresh instantiation."""
        store1 = SQLiteRoleStateStore(db_path=db_file)
        store1.save_state("alpha", {"worker": "gpt-4", "task": "T-01", "version": 2})

        # Simulate restart — new Python object, same DB file
        store2 = SQLiteRoleStateStore(db_path=db_file)
        loaded = store2.load_state("alpha")

        assert loaded is not None
        assert loaded["worker"] == "gpt-4"
        assert loaded["task"] == "T-01"
        assert loaded["version"] == 2

    def test_role_runtime_state_survives_new_instance(self, db_file: str) -> None:
        """Full RoleRuntimeState object survives restart."""
        original = RoleRuntimeState(
            role_id="prime",
            current_worker="claude-3-opus",
            current_task_id="task-999",
            session_id="sess-abc",
            last_active=datetime.now(UTC),
            binding_strategy="long_term",
            accumulated_load=0.75,
            version=5,
        )

        store1 = SQLiteRoleStateStore(db_path=db_file)
        assert store1.save(original) is True

        store2 = SQLiteRoleStateStore(db_path=db_file)
        recovered = store2.get("prime")

        assert recovered is not None
        assert recovered.role_id == "prime"
        assert recovered.current_worker == "claude-3-opus"
        assert recovered.current_task_id == "task-999"
        assert recovered.session_id == "sess-abc"
        assert recovered.binding_strategy == "long_term"
        assert abs(recovered.accumulated_load - 0.75) < 1e-9
        assert recovered.version == 5

    def test_multiple_roles_persist_independently(self, db_file: str) -> None:
        store = SQLiteRoleStateStore(db_path=db_file)
        for i in range(5):
            store.save_state(f"role-{i}", {"index": i, "active": i % 2 == 0})

        store2 = SQLiteRoleStateStore(db_path=db_file)
        assert len(store2.list_states()) == 5
        for i in range(5):
            data = store2.load_state(f"role-{i}")
            assert data is not None
            assert data["index"] == i

    def test_upsert_updates_existing(self, db_file: str) -> None:
        store1 = SQLiteRoleStateStore(db_path=db_file)
        store1.save_state("role-x", {"v": 1})

        store2 = SQLiteRoleStateStore(db_path=db_file)
        store2.save_state("role-x", {"v": 2})

        store3 = SQLiteRoleStateStore(db_path=db_file)
        assert store3.load_state("role-x")["v"] == 2  # type: ignore[index]

    def test_delete_persists_across_instances(self, db_file: str) -> None:
        store1 = SQLiteRoleStateStore(db_path=db_file)
        store1.save_state("to-delete", {"x": 1})

        store2 = SQLiteRoleStateStore(db_path=db_file)
        assert store2.delete_state("to-delete") is True

        store3 = SQLiteRoleStateStore(db_path=db_file)
        assert store3.load_state("to-delete") is None


# ---------------------------------------------------------------------------
# Version tracking across restarts
# ---------------------------------------------------------------------------


class TestVersionTracking:
    def test_version_increments_on_clear(self, db_file: str) -> None:
        state = RoleRuntimeState(
            role_id="versioned",
            last_active=datetime.now(UTC),
            version=1,
        )
        store1 = SQLiteRoleStateStore(db_path=db_file)
        store1.save(state)

        state.clear()  # bumps version to 2
        store1.save(state)

        store2 = SQLiteRoleStateStore(db_path=db_file)
        assert store2.get_version("versioned") == 2

    def test_get_version_zero_for_missing(self, db_file: str) -> None:
        store = SQLiteRoleStateStore(db_path=db_file)
        assert store.get_version("never-saved") == 0
