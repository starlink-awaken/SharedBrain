from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Symphony TriggerEngine async dispatch
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Trigger Engine ≡ Test
# 内涵 ≝ {Test, Trigger, Engine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTriggerEngine)}
# 功能 ⊢ {Test_Trigger, Trigger_Engine, Engine_Init}
# =============================================================================
import asyncio
import logging
from typing import Never

import pytest

from organs.D_Execution.organs.symphony.models import (
    SymphonyStage,
    Trigger,
    TriggerType,
)
from organs.D_Execution.organs.symphony.stage_manager import StageManager
from organs.D_Execution.organs.symphony.trigger_engine import (
    TriggerEngine,
    create_default_triggers,
    setup_trigger_engine,
)

_log = logging.getLogger(__name__)


class TestTriggerEngineInitialization:
    """测试 TriggerEngine 初始化"""

    def test_initial_state(self) -> None:
        """测试初始状态"""
        engine = TriggerEngine()
        assert len(engine.get_all_triggers()) == 0
        assert len(engine.get_history()) == 0
        assert engine.get_status()["is_running"] is False

    def test_initial_with_stage_manager(self) -> None:
        """测试带阶段管理器初始化"""
        manager = StageManager()
        engine = TriggerEngine(stage_manager=manager)

        assert engine._stage_manager is manager


class TestTriggerEngineRegistration:
    """测试触发器注册"""

    def test_register_trigger(self) -> None:
        """测试注册触发器"""
        engine = TriggerEngine()
        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)

        assert len(engine.get_all_triggers()) == 1
        assert engine.get_trigger("test_trigger") is trigger

    def test_unregister_trigger(self) -> None:
        """测试注销触发器"""
        engine = TriggerEngine()
        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)
        engine.unregister_trigger("test_trigger")

        assert len(engine.get_all_triggers()) == 0
        assert engine.get_trigger("test_trigger") is None

    def test_enable_disable_trigger(self) -> None:
        """测试启用/禁用触发器"""
        engine = TriggerEngine()
        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)

        # 默认启用
        assert engine.get_trigger("test_trigger").enabled is True

        # 禁用
        engine.disable_trigger("test_trigger")
        assert engine.get_trigger("test_trigger").enabled is False

        # 重新启用
        engine.enable_trigger("test_trigger")
        assert engine.get_trigger("test_trigger").enabled is True


class TestTriggerEngineEvaluation:
    """测试触发器评估"""

    def test_evaluate_and_trigger_success(self) -> None:
        """测试评估并触发（成功）"""
        engine = TriggerEngine()
        triggered_results = []

        def action() -> str:
            triggered_results.append("triggered")
            return "action_result"

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("value", 0) >= 0.5,
            action=action,
        )

        engine.register_trigger(trigger)

        # 条件满足
        results = engine.evaluate_and_trigger({"value": 0.6})

        assert len(results) == 1
        assert results[0].triggered is True
        assert results[0].action_result == "action_result"
        assert len(triggered_results) == 1

    def test_evaluate_and_trigger_failure(self) -> None:
        """测试评估并触发（失败）"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("value", 0) >= 0.5,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)

        # 条件不满足
        results = engine.evaluate_and_trigger({"value": 0.3})

        assert len(results) == 1
        assert results[0].triggered is False

    def test_evaluate_and_trigger_priority_order(self) -> None:
        """测试优先级顺序"""
        engine = TriggerEngine()
        execution_order = []

        trigger_high = Trigger(
            id="high_priority",
            name="High Priority",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: execution_order.append("high"),
            priority=100,
        )

        trigger_low = Trigger(
            id="low_priority",
            name="Low Priority",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: execution_order.append("low"),
            priority=50,
        )

        engine.register_trigger(trigger_high)
        engine.register_trigger(trigger_low)

        engine.evaluate_and_trigger({})

        # 高优先级先执行
        assert execution_order == ["high", "low"]

    def test_evaluate_and_trigger_disabled(self) -> None:
        """测试禁用的触发器不执行"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
            enabled=False,
        )

        engine.register_trigger(trigger)
        results = engine.evaluate_and_trigger({})

        assert len(results) == 0

    def test_evaluate_and_trigger_error_handling(self) -> None:
        """测试错误处理"""
        engine = TriggerEngine()

        def failing_action() -> Never:
            raise Exception("Action failed")

        trigger = Trigger(
            id="failing_trigger",
            name="Failing Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=failing_action,
        )

        engine.register_trigger(trigger)
        results = engine.evaluate_and_trigger({})

        assert len(results) == 1
        assert results[0].triggered is False
        assert "失败" in results[0].message or "failed" in results[0].message.lower()


class TestTriggerEngineHistory:
    """测试历史记录"""

    def test_history_recording(self) -> None:
        """测试历史记录"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)
        engine.evaluate_and_trigger({})
        engine.evaluate_and_trigger({})

        history = engine.get_history()
        assert len(history) == 2

    def test_clear_history(self) -> None:
        """测试清除历史"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "result",
        )

        engine.register_trigger(trigger)
        engine.evaluate_and_trigger({})
        engine.clear_history()

        assert len(engine.get_history()) == 0


class TestTriggerEngineStatus:
    """测试状态查询"""

    def test_get_status(self) -> None:
        """测试获取状态"""
        engine = TriggerEngine()

        engine.register_trigger(
            Trigger(
                id="enabled_trigger",
                name="Enabled",
                trigger_type=TriggerType.CONDITION_MET,
                condition=lambda ctx: True,
                action=lambda: "result",
            )
        )

        engine.register_trigger(
            Trigger(
                id="disabled_trigger",
                name="Disabled",
                trigger_type=TriggerType.CONDITION_MET,
                condition=lambda ctx: True,
                action=lambda: "result",
                enabled=False,
            )
        )

        status = engine.get_status()

        assert status["total_triggers"] == 2
        assert status["enabled_triggers"] == 1
        assert status["disabled_triggers"] == 1
        assert "enabled_trigger" in status["trigger_names"]
        assert "disabled_trigger" in status["trigger_names"]


class TestDefaultTriggers:
    """测试默认触发器"""

    def test_create_default_triggers(self) -> None:
        """测试创建默认触发器"""
        manager = StageManager()

        triggers = create_default_triggers(manager)

        assert len(triggers) == 4
        assert triggers[0].id == "anchoring_to_scaffolding"
        assert triggers[1].id == "scaffolding_to_implementation"
        assert triggers[2].id == "implementation_to_polishing"
        assert triggers[3].id == "polishing_to_complete"

    def test_setup_trigger_engine(self) -> None:
        """测试设置触发器引擎"""
        manager = StageManager()

        engine = setup_trigger_engine(manager)

        assert engine._stage_manager is manager
        assert len(engine.get_all_triggers()) == 4


class TestTriggerEngineWithStageManager:
    """测试触发器引擎与阶段管理器集成"""

    def test_auto_transition_anchoring_to_scaffolding(self) -> None:
        """测试自动转换 ANCHORING -> SCAFFOLDING"""
        manager = StageManager()
        engine = TriggerEngine(stage_manager=manager)

        # 注册默认触发器
        triggers = create_default_triggers(manager)
        for trigger in triggers:
            engine.register_trigger(trigger)

        # 启动
        manager.start(task={"id": "task_001"})
        assert manager.get_current_stage() == SymphonyStage.ANCHORING

        # 满足条件
        manager.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )

        # 触发转换
        results = engine.evaluate_and_trigger()

        # 检查转换结果
        triggered = [r for r in results if r.triggered]
        assert len(triggered) >= 1
        assert manager.get_current_stage() == SymphonyStage.SCAFFOLDING

    def test_auto_transition_full_lifecycle(self) -> None:
        """测试完整生命周期自动转换"""
        manager = StageManager()
        engine = TriggerEngine(stage_manager=manager)

        triggers = create_default_triggers(manager)
        for trigger in triggers:
            engine.register_trigger(trigger)

        # 启动
        manager.start(task={"id": "task_001"})

        # 设置所有条件
        manager.update_context(
            {
                "context_completeness": 0.96,
                "ambiguities": [],
                "truth_locked": True,
                "architecture": {"layers": ["A", "B", "C"]},
                "contract_signed": True,
                "dependency_graph": {"nodes": []},
                "code_completion_rate": 0.96,
                "code_coverage": 0.85,
                "critical_issues": 0,
                "tests_passed": True,
                "performance_score": 0.92,
                "self_review_score": 0.88,
            }
        )

        # 触发所有转换
        engine.evaluate_and_trigger()

        # 应该直接转换到 COMPLETE
        assert manager.is_complete() is True


class TestTriggerEngineAsync:
    """测试异步监控"""

    @pytest.mark.asyncio
    async def test_start_monitoring(self) -> None:
        """测试启动监控"""
        engine = TriggerEngine()
        trigger_count = []

        trigger = Trigger(
            id="test_trigger",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: trigger_count.append(1),
        )

        engine.register_trigger(trigger)

        # 启动监控任务
        await engine.start_monitoring_task(interval=0.1)

        # 等待一段时间
        await asyncio.sleep(0.3)

        # 停止监控
        engine.stop_monitoring()

        # 触发器应该被多次调用
        assert len(trigger_count) >= 2

    @pytest.mark.asyncio
    async def test_stop_monitoring(self) -> None:
        """测试停止监控"""
        engine = TriggerEngine()

        await engine.start_monitoring_task(interval=0.1)
        assert engine._running is True

        engine.stop_monitoring()
        assert engine._running is False
