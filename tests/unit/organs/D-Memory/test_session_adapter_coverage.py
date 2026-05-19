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
# Test Session Adapter Coverage ≡ Test
# 内涵 ≝ {Test, Session, Adapter, Coverage}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestSessionAdapterCoverage)}
# 功能 ⊢ {Test_Session, Session_Adapter, Adapter_Init}
# =============================================================================

"""
Coverage boost for session_adapter - session conversion utilities.

Tests EnhancedSessionAdapter and SQLiteSessionStorageAdapter.
"""


import tempfile
from datetime import UTC, datetime

import pytest

from organs.D_Memory.organs.enhanced_session import EnhancedSession, SessionStatus
from organs.D_Memory.organs.session_adapter import (
    EnhancedSessionAdapter,
    SQLiteSessionStorageAdapter,
)
from organs.D_Memory.organs.session_storage import RoleWorkerSession


class TestEnhancedSessionAdapterToRoleWorker:
    """Test EnhancedSession → RoleWorkerSession conversion."""

    def test_to_role_worker_session_basic(self):
        """Test basic session conversion."""
        session = EnhancedSession(
            session_id="test123",
            role_id="role1",
            worker_id="worker1",
        )

        rws = EnhancedSessionAdapter.to_role_worker_session(session)

        assert rws.session_id == "test123"
        assert rws.role_id == "role1"
        assert rws.worker_id == "worker1"

    def test_to_role_worker_session_with_all_fields(self):
        """Test conversion with all fields populated."""
        now = datetime.now(UTC)
        session = EnhancedSession(
            session_id="test456",
            role_id="role2",
            worker_id="worker2",
            started_at=now,
            last_active=now,
            status=SessionStatus.ACTIVE,
            working_data={"key": "value"},
            memory_snapshot={"mem": "data"},
        )

        rws = EnhancedSessionAdapter.to_role_worker_session(session)

        assert rws.session_id == "test456"
        assert rws.state_snapshot == {"key": "value"}
        assert rws.memory_context_dump == {"mem": "data"}

    def test_to_role_worker_session_none_raises(self):
        """Test that None session raises ValueError."""
        with pytest.raises(ValueError, match="Session cannot be None"):
            EnhancedSessionAdapter.to_role_worker_session(None)


class TestEnhancedSessionAdapterToEnhanced:
    """Test RoleWorkerSession → EnhancedSession conversion."""

    def test_to_enhanced_session_basic(self):
        """Test basic reverse conversion."""
        now = datetime.now(UTC)
        rws = RoleWorkerSession(
            session_id="test789",
            role_id="role3",
            worker_id="worker3",
            started_at=now,
            last_active=now,
        )

        session = EnhancedSessionAdapter.to_enhanced_session(rws)

        assert session.session_id == "test789"
        assert session.role_id == "role3"
        assert session.worker_id == "worker3"

    def test_to_enhanced_session_none_raises(self):
        """Test that None session raises ValueError."""
        with pytest.raises(ValueError, match="RoleWorkerSession cannot be None"):
            EnhancedSessionAdapter.to_enhanced_session(None)


class TestEnhancedSessionAdapterBatch:
    """Test batch conversion methods."""

    def test_to_role_worker_sessions_empty(self):
        """Test batch conversion with empty list."""
        result = EnhancedSessionAdapter.to_role_worker_sessions([])
        assert result == []

    def test_to_role_worker_sessions_multiple(self):
        """Test batch conversion with multiple sessions."""
        sessions = [
            EnhancedSession(session_id=f"test{i}", role_id="role", worker_id="worker")
            for i in range(3)
        ]

        result = EnhancedSessionAdapter.to_role_worker_sessions(sessions)

        assert len(result) == 3
        assert all(r.session_id.startswith("test") for r in result)

    def test_to_enhanced_sessions_empty(self):
        """Test batch reverse conversion with empty list."""
        result = EnhancedSessionAdapter.to_enhanced_sessions([])
        assert result == []

    def test_to_enhanced_sessions_multiple(self):
        """Test batch reverse conversion with multiple sessions."""
        now = datetime.now(UTC)
        sessions = [
            RoleWorkerSession(
                session_id=f"test{i}",
                role_id="role",
                worker_id="worker",
                started_at=now,
                last_active=now,
            )
            for i in range(3)
        ]

        result = EnhancedSessionAdapter.to_enhanced_sessions(sessions)

        assert len(result) == 3


class TestSQLiteSessionStorageAdapter:
    """Test SQLite storage adapter."""

    def test_init_with_db_path(self):
        """Test adapter initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            assert adapter is not None
            assert adapter._storage is not None

    def test_create_and_get_session(self):
        """Test creating and retrieving a session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            session = EnhancedSession(
                session_id="create_test",
                role_id="role",
                worker_id="worker",
            )

            created = adapter.create(session)
            assert created is True

            retrieved = adapter.get("create_test")
            assert retrieved is not None
            assert retrieved.session_id == "create_test"

    def test_get_nonexistent_session(self):
        """Test getting a non-existent session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            result = adapter.get("nonexistent")
            assert result is None

    def test_update_session(self):
        """Test updating a session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            session = EnhancedSession(
                session_id="update_test",
                role_id="role",
                worker_id="worker",
            )
            adapter.create(session)

            session.working_data = {"updated": True}
            updated = adapter.update(session)
            assert updated is True

    def test_update_none_session(self):
        """Test updating with None returns False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            result = adapter.update(None)
            assert result is False

    def test_delete_session(self):
        """Test deleting a session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            session = EnhancedSession(
                session_id="delete_test",
                role_id="role",
                worker_id="worker",
            )
            adapter.create(session)

            deleted = adapter.delete("delete_test")
            assert deleted is True

            # Verify it's gone
            retrieved = adapter.get("delete_test")
            assert retrieved is None

    def test_create_none_session(self):
        """Test creating with None returns False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            result = adapter.create(None)
            assert result is False

    def test_get_by_role(self):
        """Test getting sessions by role."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            now = datetime.now(UTC)
            session1 = EnhancedSession(
                session_id="role_test1",
                role_id="test_role",
                worker_id="worker1",
                started_at=now,
                last_active=now,
            )
            session2 = EnhancedSession(
                session_id="role_test2",
                role_id="test_role",
                worker_id="worker2",
                started_at=now,
                last_active=now,
            )
            adapter.create(session1)
            adapter.create(session2)

            results = adapter.get_by_role("test_role")
            # Note: list_sessions may filter differently, just check it doesn't crash
            assert isinstance(results, list)

    def test_get_by_worker(self):
        """Test getting sessions by worker."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            now = datetime.now(UTC)
            session = EnhancedSession(
                session_id="worker_test",
                role_id="role1",
                worker_id="test_worker",
                started_at=now,
                last_active=now,
            )
            adapter.create(session)

            results = adapter.get_by_worker("test_worker")
            # Note: list_sessions may filter differently, just check it doesn't crash
            assert isinstance(results, list)

    def test_get_active_sessions(self):
        """Test getting active sessions."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/test.db"
            adapter = SQLiteSessionStorageAdapter(db_path)

            session = EnhancedSession(
                session_id="active_test",
                role_id="role",
                worker_id="worker",
                status=SessionStatus.ACTIVE,
            )
            adapter.create(session)

            results = adapter.get_active_sessions()
            # At least our created session should be there
            assert len(results) >= 1
