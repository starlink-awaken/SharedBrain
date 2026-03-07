# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_CheckpointManager ≡ Checkpoint_Tests
# 内涵 ≝ {Test, Checkpoint, Verify}
# 外延 ≝ {t | t ∈ tests ∧ tests(t, CheckpointManager)}
# 功能 ⊢ {TestPolicy, TestCRUD}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] TEST_SUITE"
Summary: 'CheckpointManager 单元测试'
Tags:
- test
- checkpoint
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

# Add paths
_root = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
_organs_path = os.path.join(_root, "organs", "D-Memory", "organs")
_exec_path = os.path.join(_root, "organs", "D-Execution", "organs")

for p in [_exec_path, _organs_path]:
    if p not in sys.path:
        sys.path.insert(0, p)


class TestCheckpointPolicies:
    """检查点策略测试"""

    @pytest.fixture
    def session(self):
        """创建测试用 EnhancedSession"""
        from enhanced_session import EnhancedSession, SessionStatus

        return EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id="test_role",
            worker_id="test_worker",
            status=SessionStatus.ACTIVE,
            persistence_version=1,
        )

    def test_timed_policy_always_create_if_no_checkpoint(self, session):
        """测试定时策略 - 无检查点时创建"""
        from checkpoint_manager import TimedPolicy

        policy = TimedPolicy(interval_seconds=60)
        assert policy.should_create_checkpoint(session) is True

    def test_timed_policy_no_create_if_recent(self, session):
        """测试定时策略 - 最近有检查点时不创建"""
        from checkpoint_manager import TimedPolicy

        session.last_checkpoint = datetime.now(timezone.utc)

        policy = TimedPolicy(interval_seconds=60)
        assert policy.should_create_checkpoint(session) is False

    def test_operation_policy_interval(self, session):
        """测试操作策略 - 达到间隔创建"""
        from checkpoint_manager import OperationPolicy

        session.persistence_version = 10

        policy = OperationPolicy(interval=10)
        assert policy.should_create_checkpoint(session) is True

    def test_operation_policy_not_interval(self, session):
        """测试操作策略 - 未达到间隔不创建"""
        from checkpoint_manager import OperationPolicy

        session.persistence_version = 5

        policy = OperationPolicy(interval=10)
        assert policy.should_create_checkpoint(session) is False

    def test_hybrid_policy(self, session):
        """测试混合策略"""
        from checkpoint_manager import HybridPolicy

        policy = HybridPolicy()
        assert policy.should_create_checkpoint(session) is True


class TestSQLiteCheckpointStorage:
    """检查点存储测试"""

    @pytest.fixture
    def db_path(self):
        """创建临时数据库"""
        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        yield db_file
        if os.path.exists(db_file):
            os.unlink(db_file)

    @pytest.fixture
    def storage(self, db_path):
        """创建存储"""
        from checkpoint_manager import SQLiteCheckpointStorage

        return SQLiteCheckpointStorage(db_path)

    @pytest.fixture
    def checkpoint(self):
        """创建测试检查点"""
        from checkpoint_manager import SessionCheckpoint

        return SessionCheckpoint(
            session_id="test_session",
            version=1,
            working_data={"key": "value"},
            memory_snapshot={"memory": "data"},
        )

    def test_save_and_get(self, storage, checkpoint):
        """测试保存和获取"""
        result = storage.save(checkpoint)
        assert result is True

        retrieved = storage.get(checkpoint.checkpoint_id)
        assert retrieved is not None
        assert retrieved.session_id == checkpoint.session_id
        assert retrieved.working_data == checkpoint.working_data

    def test_get_latest(self, storage):
        """测试获取最新检查点"""
        from checkpoint_manager import SessionCheckpoint

        session_id = "test_session_latest"

        cp1 = SessionCheckpoint(session_id=session_id, version=1)
        cp2 = SessionCheckpoint(session_id=session_id, version=2)

        storage.save(cp1)
        storage.save(cp2)

        latest = storage.get_latest(session_id)
        assert latest is not None
        assert latest.version == 2

    def test_list(self, storage):
        """测试列出检查点"""
        from checkpoint_manager import SessionCheckpoint

        session_id = "test_session_list"

        for i in range(3):
            cp = SessionCheckpoint(session_id=session_id, version=i + 1)
            storage.save(cp)

        checkpoints = storage.list(session_id)
        assert len(checkpoints) == 3

    def test_delete(self, storage, checkpoint):
        """测试删除"""
        storage.save(checkpoint)

        result = storage.delete(checkpoint.checkpoint_id)
        assert result is True

        retrieved = storage.get(checkpoint.checkpoint_id)
        assert retrieved is None


class TestCheckpointManager:
    """检查点管理器测试"""

    @pytest.fixture
    def db_path(self):
        """创建临时数据库"""
        fd, db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        yield db_file
        if os.path.exists(db_file):
            os.unlink(db_file)

    @pytest.fixture
    def manager(self, db_path):
        """创建管理器"""
        from checkpoint_manager import CheckpointManager, SQLiteCheckpointStorage

        storage = SQLiteCheckpointStorage(db_path)
        return CheckpointManager(storage=storage)

    @pytest.fixture
    def session(self):
        """创建测试用 EnhancedSession"""
        from enhanced_session import EnhancedSession, SessionStatus

        return EnhancedSession(
            session_id=str(uuid.uuid4()),
            role_id="test_role",
            worker_id="test_worker",
            status=SessionStatus.ACTIVE,
            working_data={"key": "value"},
            memory_snapshot={"memory": "data"},
        )

    def test_create_checkpoint(self, manager, session):
        """测试创建检查点"""
        checkpoint = manager.maybe_create_checkpoint(session, force=True)

        assert checkpoint is not None
        assert checkpoint.session_id == session.session_id
        assert checkpoint.working_data == session.working_data

    def test_restore_checkpoint(self, manager, session):
        """测试恢复检查点"""
        manager.maybe_create_checkpoint(session, force=True)

        session.working_data["new_key"] = "new_value"

        restored = manager.restore_checkpoint(session.session_id)

        assert restored is not None
        assert restored["working_data"]["key"] == "value"
        assert "new_key" not in restored["working_data"]

    def test_cleanup_old_checkpoints(self, manager):
        """测试清理旧检查点"""
        from enhanced_session import EnhancedSession

        session_id = "test_cleanup"

        manager.max_checkpoints = 3

        for i in range(5):
            session = EnhancedSession(
                session_id=session_id,
                role_id="test",
                worker_id="test",
            )
            session.persistence_version = i + 1
            manager.maybe_create_checkpoint(session, force=True)

        count = manager.get_checkpoint_count(session_id)
        assert count == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
