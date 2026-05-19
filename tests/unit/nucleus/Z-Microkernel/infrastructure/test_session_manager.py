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
# Test Session Manager ≡ Test
# 内涵 ≝ {Test, Session, Manager}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSessionManager)}
# 功能 ⊢ {Test_Session, Session_Manager, Manager_Init}
# =============================================================================

"""
Tests for nucleus.Z_Microkernel.infrastructure.session.session_manager
"""


import os
import shutil
import tempfile

import pytest

from nucleus.Z_Microkernel.infrastructure.session.session_manager import SessionManager
from nucleus.Z_Spore.interfaces.role import Role


@pytest.fixture
def temp_db_path():
    """Provide temporary database path."""
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test_sessions.db")
    yield db_path
    shutil.rmtree(temp_dir, ignore_errors=True)


class TestSessionManager:
    """Test SessionManager functionality."""

    def test_init_with_custom_path(self, temp_db_path):
        """Test initialization with custom storage path."""
        manager = SessionManager(storage_path=temp_db_path)
        assert manager.storage_path == temp_db_path
        assert os.path.exists(temp_db_path)

    def test_init_creates_database_table(self, temp_db_path):
        """Test that initialization creates sessions table."""
        _manager = SessionManager(storage_path=temp_db_path)  # noqa: F841
        # Verify table exists by trying to query it
        import sqlite3

        conn = sqlite3.connect(temp_db_path)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'"
        )
        result = cursor.fetchone()
        conn.close()
        assert result is not None

    def test_create_session(self, temp_db_path):
        """Test creating a new session."""
        manager = SessionManager(storage_path=temp_db_path)
        soul_data = {"role": "assistant", "traits": {"name": "Test"}}

        session_id = manager.create_session(soul_data)

        assert session_id is not None
        assert isinstance(session_id, str)
        assert len(session_id) > 0

    def test_get_current_role_returns_none_for_nonexistent(self, temp_db_path):
        """Test getting role for non-existent session returns None."""
        manager = SessionManager(storage_path=temp_db_path)
        role = manager.get_current_role("nonexistent_id")
        assert role is None

    def test_get_current_role_returns_valid_role(self, temp_db_path):
        """Test getting role for existing session returns Role object."""
        manager = SessionManager(storage_path=temp_db_path)
        soul_data = {"role": "assistant", "traits": {"name": "Test"}}

        session_id = manager.create_session(soul_data)
        role = manager.get_current_role(session_id)

        assert role is not None
        assert isinstance(role, Role)

    def test_update_session_trait(self, temp_db_path):
        """Test updating session trait."""
        manager = SessionManager(storage_path=temp_db_path)
        soul_data = {"role": "assistant", "traits": {"name": "Test"}}

        session_id = manager.create_session(soul_data)
        manager.update_session_trait(session_id, "new_trait", "new_value")

        role = manager.get_current_role(session_id)
        # Trait should be updated
        assert role is not None

    def test_update_session_trait_nonexistent_session(self, temp_db_path):
        """Test updating trait for nonexistent session doesn't crash."""
        manager = SessionManager(storage_path=temp_db_path)
        # Should not raise exception
        manager.update_session_trait("nonexistent", "key", "value")

    def test_multiple_sessions(self, temp_db_path):
        """Test managing multiple sessions."""
        manager = SessionManager(storage_path=temp_db_path)

        session1 = manager.create_session({"role": "assistant"})
        session2 = manager.create_session({"role": "user"})

        assert session1 != session2

        role1 = manager.get_current_role(session1)
        role2 = manager.get_current_role(session2)

        assert role1 is not None
        assert role2 is not None


class TestSessionManagerIntegration:
    """Integration tests for SessionManager."""

    def test_session_persistence_across_instances(self, temp_db_path):
        """Test that sessions persist across manager instances."""
        # Create session with first manager
        manager1 = SessionManager(storage_path=temp_db_path)
        soul_data = {"role": "assistant", "traits": {"name": "Persistent"}}
        session_id = manager1.create_session(soul_data)

        # Retrieve with second manager
        manager2 = SessionManager(storage_path=temp_db_path)
        role = manager2.get_current_role(session_id)

        assert role is not None
        assert isinstance(role, Role)

    def test_concurrent_session_access(self, temp_db_path):
        """Test concurrent access to sessions."""
        import threading

        manager = SessionManager(storage_path=temp_db_path)
        session_ids = []
        errors = []

        def create_session():
            try:
                sid = manager.create_session({"role": "test"})
                session_ids.append(sid)
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=create_session) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(session_ids) == 5
