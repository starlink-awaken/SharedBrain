# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_SessionEnergy ≡ Energy_Tracker_Tests
# 内涵 ≝ {Test, Energy, Verify}
# 外延 ≝ {t | t ∈ tests ∧ tests(t, SessionEnergy)}
# 功能 ⊢ {TestCharge, TestBudget}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Devil'
Layer: L3
Constraint: "[!!] TEST_SUITE"
Summary: 'SessionEnergyTracker 单元测试'
Tags:
- test
- energy
- tracker
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
import os
import sys

sys.path.insert(0, "organs/D-Memory/organs")


import sys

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


import pytest


class TestOperationCost:
    """操作成本测试"""

    def test_session_create_cost(self):
        """测试会话创建成本"""
        from session_energy import OperationCost

        assert OperationCost.SESSION_CREATE.value == 10.0

    def test_session_update_cost(self):
        """测试会话更新成本"""
        from session_energy import OperationCost

        assert OperationCost.SESSION_UPDATE.value == 1.0

    def test_checkpoint_cost(self):
        """测试检查点成本"""
        from session_energy import OperationCost

        assert OperationCost.CHECKPOINT_CREATE.value == 5.0


class TestSessionEnergyTracker:
    """会话能量追踪器测试"""

    def test_create_tracker(self):
        """测试创建追踪器"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=1000.0,
        )

        assert tracker.session_id == "test_session"
        assert tracker.budget == 1000.0
        assert tracker.consumed == 0.0
        assert tracker.reserved == 0.0

    def test_charge(self):
        """测试扣费"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=100.0,
        )

        cost = tracker.charge("SESSION_UPDATE")

        assert cost == 1.0  # 默认更新成本
        assert tracker.consumed == 1.0

    def test_insufficient_energy(self):
        """测试能量不足"""
        from session_energy import InsufficientEnergyError, SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=9.0,  # Less than SESSION_CREATE cost (10.0)
        )

        with pytest.raises(InsufficientEnergyError):
            tracker.charge("SESSION_CREATE")  # 需要 10.0

    def test_reserve(self):
        """测试预留"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=100.0,
        )

        result = tracker.reserve(50.0)
        assert result is True
        assert tracker.reserved == 50.0

        # 预留超过余额
        result = tracker.reserve(60.0)
        assert result is False

    def test_release(self):
        """测试释放预留"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=100.0,
        )

        tracker.reserve(50.0)
        tracker.release(20.0)

        assert tracker.reserved == 30.0

        # 释放超过预留
        tracker.release(50.0)
        assert tracker.reserved == 0

    def test_get_balance(self):
        """测试获取余额"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=100.0,
        )

        tracker.charge("SESSION_UPDATE")

        assert tracker.get_balance() == 99.0

    def test_close(self):
        """测试关闭"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=100.0,
        )

        tracker.charge("SESSION_UPDATE")

        report = tracker.close()

        assert report["session_id"] == "test_session"
        assert report["consumed"] > 0
        assert "closed_at" in report

    def test_operation_count(self):
        """测试操作计数"""
        from session_energy import SessionEnergyTracker

        tracker = SessionEnergyTracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=1000.0,
        )

        tracker.charge("SESSION_UPDATE")
        tracker.charge("SESSION_UPDATE")
        tracker.charge("SESSION_UPDATE")

        assert tracker.operations["SESSION_UPDATE"] == 3


class TestSessionEnergyManager:
    """会话能量管理器测试"""

    def test_create_and_get_tracker(self):
        """测试创建和获取追踪器"""
        from session_energy import SessionEnergyManager

        manager = SessionEnergyManager()

        tracker = manager.create_tracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=1000.0,
        )

        assert tracker is not None

        retrieved = manager.get_tracker("test_session")
        assert retrieved is tracker

    def test_duplicate_session(self):
        """测试重复会话"""
        from session_energy import SessionAlreadyExistsError, SessionEnergyManager

        manager = SessionEnergyManager()

        manager.create_tracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=1000.0,
        )

        with pytest.raises(SessionAlreadyExistsError):
            manager.create_tracker(
                session_id="test_session",
                agent_id="test_agent",
                budget=1000.0,
            )

    def test_close_tracker(self):
        """测试关闭追踪器"""
        from session_energy import SessionEnergyManager

        manager = SessionEnergyManager()

        manager.create_tracker(
            session_id="test_session",
            agent_id="test_agent",
            budget=1000.0,
        )

        report = manager.close_tracker("test_session")

        assert report is not None
        assert manager.get_tracker("test_session") is None

    def test_total_consumed(self):
        """测试总消耗"""
        from session_energy import SessionEnergyManager

        manager = SessionEnergyManager()

        manager.create_tracker(session_id="s1", agent_id="a1", budget=1000.0)
        manager.create_tracker(session_id="s2", agent_id="a2", budget=1000.0)

        # Both will charge SESSION_CREATE (10.0)
        total = manager.get_total_consumed()

        assert total >= 20.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
