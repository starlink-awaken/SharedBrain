# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SessionAdapter ≡ Session_Adapter_Tests
# 内涵 ≝ {Adapter, Test, Verify}
# 外延 ≝ {t | t ∈ tests ∧ tests(t, SessionAdapter)}
# 功能 ⊢ {TestConversion, TestStorage}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] TEST_SUITE"
Summary: 'EnhancedSessionAdapter 单元测试'
Tags:
- test
- adapter
- session
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
import os
import sys

sys.path.insert(0, "organs/D-Memory/organs")


import sys
import tempfile
import uuid
from datetime import datetime, timezone

import pytest

# Add paths - match the project's module resolution pattern
_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
_organs_path = os.path.join(_root, "organs", "D-Memory", "organs")
_exec_path = os.path.join(_root, "organs", "D-Execution", "organs")

# Insert in proper order (D-Execution first to avoid circular imports)
for p in [_exec_path, _organs_path]:
    if p not in sys.path:
        sys.path.insert(0, p)


class TestEnhancedSessionAdapter:
    """EnhancedSessionAdapter 测试套件"""

    @pytest.fixture
    def session(self):
        """创建测试用 EnhancedSession"""
        from enhanced_session import EnhancedSession, SessionStatus

        session = EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id="role_test_001",
            worker_id="worker_test_001",
            task_context={"task_id": "task_001", "input": "test"},
            status=SessionStatus.ACTIVE,
            working_data={"key1": "value1", "key2": 123},
            memory_snapshot={"episodes": [], "semantic": {}},
        )
        return session

    @pytest.fixture
    def role_worker_session(self):
        """创建测试用 RoleWorkerSession"""
        from session_storage import RoleWorkerSession

        return RoleWorkerSession(
            session_id=str(uuid.uuid4()),
            role_id="role_test_002",
            worker_id="worker_test_002",
            started_at=datetime.now(timezone.utc),
            last_active=datetime.now(timezone.utc),
            state_snapshot={"state_key": "state_value"},
            memory_context_dump={"memory": "data"},
            status="active",
        )

    def test_to_role_worker_session(self, session):
        """测试 EnhancedSession → RoleWorkerSession 转换"""
        from session_adapter import EnhancedSessionAdapter

        rws = EnhancedSessionAdapter.to_role_worker_session(session)

        assert rws is not None
        assert rws.session_id == session.session_id
        assert rws.role_id == session.role_id
        assert rws.worker_id == session.worker_id
        assert rws.status == "active"
        assert rws.state_snapshot == session.working_data
        assert rws.memory_context_dump == session.memory_snapshot

    def test_to_enhanced_session(self, role_worker_session):
        """测试 RoleWorkerSession → EnhancedSession 转换"""
        from session_adapter import EnhancedSessionAdapter

        es = EnhancedSessionAdapter.to_enhanced_session(role_worker_session)

        assert es is not None
        assert es.session_id == role_worker_session.session_id
        assert es.role_id == role_worker_session.role_id
        assert es.worker_id == role_worker_session.worker_id
        assert es.status.value == role_worker_session.status
        assert es.working_data == role_worker_session.state_snapshot
        assert es.memory_snapshot == role_worker_session.memory_context_dump

    def test_status_conversion(self):
        """测试状态枚举转换"""
        from enhanced_session import EnhancedSession, SessionStatus
        from session_adapter import EnhancedSessionAdapter

        # 测试 Active
        session = EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id="test_role",
            worker_id="test_worker",
            status=SessionStatus.ACTIVE,
        )
        rws = EnhancedSessionAdapter.to_role_worker_session(session)
        assert rws.status == "active"

        # 转回来
        es = EnhancedSessionAdapter.to_enhanced_session(rws)
        assert es.status == SessionStatus.ACTIVE

        # 测试 Completed
        session.status = SessionStatus.COMPLETED
        rws = EnhancedSessionAdapter.to_role_worker_session(session)
        assert rws.status == "completed"

        es = EnhancedSessionAdapter.to_enhanced_session(rws)
        assert es.status == SessionStatus.COMPLETED

    def test_batch_conversion(self, session):
        """测试批量转换"""
        from session_adapter import EnhancedSessionAdapter

        sessions = [session, session]
        rws_list = EnhancedSessionAdapter.to_role_worker_sessions(sessions)
        assert len(rws_list) == 2

        es_list = EnhancedSessionAdapter.to_enhanced_sessions(rws_list)
        assert len(es_list) == 2


class TestSQLiteSessionStorageAdapter:
    """SQLiteSessionStorageAdapter 测试套件"""

    @pytest.fixture
    def db_path(self):
        """创建临时数据库"""
        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        yield db_file
        if os.path.exists(db_file):
            os.unlink(db_file)

    @pytest.fixture
    def adapter(self, db_path):
        """创建适配器"""
        from session_adapter import SQLiteSessionStorageAdapter

        return SQLiteSessionStorageAdapter(db_path)

    @pytest.fixture
    def session(self):
        """创建测试用 EnhancedSession"""
        from enhanced_session import EnhancedSession, SessionStatus

        return EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id="role_test_001",
            worker_id="worker_test_001",
            status=SessionStatus.ACTIVE,
            working_data={"key": "value"},
            memory_snapshot={"memory": "data"},
        )

    def test_create_and_get(self, adapter, session):
        """测试创建和获取"""
        # Create
        result = adapter.create(session)
        assert result is True

        # Get
        retrieved = adapter.get(session.session_id)
        assert retrieved is not None
        assert retrieved.session_id == session.session_id
        assert retrieved.role_id == session.role_id

    def test_update(self, adapter, session):
        """测试更新"""
        adapter.create(session)

        session.working_data["new_key"] = "new_value"
        result = adapter.update(session)
        assert result is True

        retrieved = adapter.get(session.session_id)
        assert retrieved.working_data.get("new_key") == "new_value"

    def test_delete(self, adapter, session):
        """测试删除"""
        adapter.create(session)

        result = adapter.delete(session.session_id)
        assert result is True

        retrieved = adapter.get(session.session_id)
        assert retrieved is None

    def test_get_by_role(self, adapter):
        """测试按角色获取"""
        from enhanced_session import EnhancedSession, SessionStatus

        role_id = "role_test_query"

        session1 = EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id=role_id,
            worker_id="worker_1",
            status=SessionStatus.ACTIVE,
        )
        session2 = EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id=role_id,
            worker_id="worker_2",
            status=SessionStatus.ACTIVE,
        )

        adapter.create(session1)
        adapter.create(session2)

        sessions = adapter.get_by_role(role_id)
        assert len(sessions) == 2

    def test_get_active_sessions(self, adapter, session):
        """测试获取活跃会话"""
        adapter.create(session)

        sessions = adapter.get_active_sessions()
        assert len(sessions) >= 1

        active_ids = [s.session_id for s in sessions]
        assert session.session_id in active_ids

    def test_session_not_found(self, adapter):
        """测试会话不存在"""
        result = adapter.get("non_existent_id")
        assert result is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
