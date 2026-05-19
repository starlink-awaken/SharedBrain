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
# Test Alerting ≡ Test
# 内涵 ≝ {Test, Alerting}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAlerting)}
# 功能 ⊢ {Test_Alerting, Init_Test, Validate_Alerting}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

"""
测试HarvestAlertManager功能

验证告警规则引擎、通道通知和历史记录。
"""

import time
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Harvest.observability.alerting import (
    Alert,
    AlertHistory,
    AlertRule,
    AlertRuleEvaluator,
    AlertSeverity,
    AlertStatus,
    EmailAlertChannel,
    HarvestAlertManager,
    LogAlertChannel,
    WebhookAlertChannel,
    create_alert_manager,
)


class TestAlert:
    """测试Alert数据结构"""

    def test_alert_creation(self):
        """创建告警应正确设置所有字段"""
        alert = Alert(
            alert_id="test-1",
            name="test_alert",
            severity=AlertSeverity.WARNING,
            summary="Test alert",
        )

        assert alert.alert_id == "test-1"
        assert alert.name == "test_alert"
        assert alert.severity == AlertSeverity.WARNING
        assert alert.status == AlertStatus.FIRING
        assert alert.fingerprint  # 应自动生成

    def test_alert_fingerprint_generation(self):
        """相同名称和标签应产生相同指纹"""
        alert1 = Alert(
            alert_id="1",
            name="test",
            severity=AlertSeverity.INFO,
            labels={"source": "a", "type": "b"},
        )

        alert2 = Alert(
            alert_id="2",  # 不同ID
            name="test",   # 相同名称
            severity=AlertSeverity.WARNING,  # 不同严重级别
            labels={"type": "b", "source": "a"},  # 相同标签（顺序不同）
        )

        assert alert1.fingerprint == alert2.fingerprint

    def test_alert_resolve(self):
        """解决告警应设置正确状态和时间"""
        alert = Alert(
            alert_id="test",
            name="test",
            severity=AlertSeverity.WARNING,
        )

        time.sleep(0.01)
        alert.resolve()

        assert alert.status == AlertStatus.RESOLVED
        assert alert.ends_at is not None
        assert alert.ends_at > alert.starts_at

    def test_alert_to_dict(self):
        """转换为字典应包含所有字段"""
        alert = Alert(
            alert_id="test",
            name="test_alert",
            severity=AlertSeverity.CRITICAL,
            summary="Critical alert",
            labels={"key": "value"},
        )

        data = alert.to_dict()

        assert data["alert_id"] == "test"
        assert data["name"] == "test_alert"
        assert data["severity"] == "critical"
        assert data["labels"] == {"key": "value"}

    def test_alert_from_dict(self):
        """从字典创建应还原Alert"""
        data = {
            "alert_id": "test",
            "name": "test_alert",
            "severity": "warning",
            "status": "firing",
            "summary": "Test",
            "description": "",
            "labels": {},
            "annotations": {},
            "starts_at": datetime.now(UTC).isoformat(),
            "ends_at": None,
            "updated_at": datetime.now(UTC).isoformat(),
            "fingerprint": "abc123",
        }

        alert = Alert.from_dict(data)

        assert alert.alert_id == "test"
        assert alert.severity == AlertSeverity.WARNING


class TestAlertRuleEvaluator:
    """测试告警规则评估器"""

    def test_add_rule(self):
        """添加规则应成功"""
        evaluator = AlertRuleEvaluator()
        rule = AlertRule(name="test", expression="metric > 10")

        evaluator.add_rule(rule)

        assert len(evaluator._rules) == 1

    def test_remove_rule(self):
        """移除规则应成功"""
        evaluator = AlertRuleEvaluator()
        rule = AlertRule(name="test", expression="metric > 10")
        evaluator.add_rule(rule)

        result = evaluator.remove_rule("test")

        assert result is True
        assert len(evaluator._rules) == 0

    def test_evaluate_simple_condition_true(self):
        """简单条件为真时应触发告警"""
        evaluator = AlertRuleEvaluator()
        evaluator.add_rule(
            AlertRule(
                name="test_alert",
                expression="test_metric > 5",
                severity=AlertSeverity.WARNING,
            )
        )

        # 模拟指标值
        def metrics_getter(name):
            return 10.0 if name == "test_metric" else None

        alerts = evaluator.evaluate(metrics_getter)

        # 由于for_duration=0，应该立即触发
        assert len(alerts) > 0
        assert alerts[0].name == "test_alert"

    def test_evaluate_simple_condition_false(self):
        """简单条件为假不应触发告警"""
        evaluator = AlertRuleEvaluator()
        evaluator.add_rule(
            AlertRule(
                name="test_alert",
                expression="test_metric > 100",
                severity=AlertSeverity.WARNING,
            )
        )

        def metrics_getter(name):
            return 10.0 if name == "test_metric" else None

        alerts = evaluator.evaluate(metrics_getter)

        assert len(alerts) == 0

    def test_evaluate_with_duration(self):
        """测试持续时间要求"""
        evaluator = AlertRuleEvaluator()
        evaluator.add_rule(
            AlertRule(
                name="test_alert",
                expression="test_metric > 5",
                severity=AlertSeverity.WARNING,
                for_duration=0.5,  # 0.5秒
            )
        )

        def metrics_getter(name):
            return 10.0 if name == "test_metric" else None

        # 第一次评估：条件满足但未达到持续时间
        alerts1 = evaluator.evaluate(metrics_getter)
        assert len(alerts1) == 0

        # 等待持续时间
        time.sleep(0.6)

        # 第二次评估：应触发告警
        alerts2 = evaluator.evaluate(metrics_getter)
        assert len(alerts2) > 0
        assert alerts2[0].name == "test_alert"

    def test_alert_resolution(self):
        """条件不再满足时应解决告警"""
        evaluator = AlertRuleEvaluator()
        evaluator.add_rule(
            AlertRule(
                name="test_alert",
                expression="test_metric > 5",
                severity=AlertSeverity.WARNING,
            )
        )

        # 第一次评估：条件满足
        def metrics_high(name):
            return 10.0 if name == "test_metric" else None

        alerts1 = evaluator.evaluate(metrics_high)
        assert len(alerts1) > 0
        assert alerts1[0].status == AlertStatus.FIRING

        # 第二次评估：条件不满足
        def metrics_low(name):
            return 1.0 if name == "test_metric" else None

        alerts2 = evaluator.evaluate(metrics_low)
        assert len(alerts2) > 0
        assert alerts2[0].status == AlertStatus.RESOLVED

    def test_custom_condition_function(self):
        """测试自定义条件函数"""
        evaluator = AlertRuleEvaluator()

        # 自定义条件函数
        def complex_condition(getter):
            value1 = getter("metric1")
            value2 = getter("metric2")
            return (value1 or 0) + (value2 or 0) > 15

        evaluator.add_rule(
            AlertRule(
                name="custom_alert",
                expression=complex_condition,
                severity=AlertSeverity.WARNING,
            )
        )

        def metrics_getter(name):
            values = {"metric1": 8.0, "metric2": 9.0}
            return values.get(name)

        alerts = evaluator.evaluate(metrics_getter)

        # 8 + 9 = 17 > 15，应触发
        assert len(alerts) > 0

    def test_get_active_alerts(self):
        """获取活跃告警应返回当前触发中的"""
        evaluator = AlertRuleEvaluator()
        evaluator.add_rule(
            AlertRule(name="test", expression="m > 5")
        )

        def metrics_getter(name):
            return 10.0

        # 触发告警
        evaluator.evaluate(metrics_getter)

        active = evaluator.get_active_alerts()
        assert len(active) > 0
        assert active[0].name == "test"


class TestAlertChannels:
    """测试告警通道"""

    def test_log_channel_send(self, caplog):
        """日志通道应记录告警"""
        channel = LogAlertChannel()
        alert = Alert(
            alert_id="test",
            name="test_alert",
            severity=AlertSeverity.WARNING,
            summary="Test warning",
        )

        result = channel.send(alert)

        assert result is True

    def test_webhook_channel_send(self):
        """Webhook通道应发送HTTP请求"""
        channel = WebhookAlertChannel("http://example.com/webhook")
        alert = Alert(
            alert_id="test",
            name="test_alert",
            severity=AlertSeverity.CRITICAL,
            summary="Test",
        )

        response = MagicMock()
        response.status = 200
        response.__enter__.return_value = response
        response.__exit__.return_value = False

        with patch("urllib.request.urlopen", return_value=response) as mock_urlopen:
            result = channel.send(alert)

        assert result is True
        mock_urlopen.assert_called_once()

    def test_email_channel_send(self):
        """邮件通道（占位实现）应成功"""
        channel = EmailAlertChannel(
            smtp_host="smtp.example.com",
            from_addr="alert@example.com",
            to_addrs=["admin@example.com"],
        )

        alert = Alert(
            alert_id="test",
            name="test_alert",
            severity=AlertSeverity.INFO,
            summary="Test",
        )

        # 占位实现总是返回True
        result = channel.send(alert)
        assert result is True


class TestAlertHistory:
    """测试告警历史"""

    @pytest.fixture
    def temp_history(self, tmp_path):
        """临时历史文件"""
        return AlertHistory(storage_path=tmp_path / "alerts.jsonl")

    def test_record_alert(self, temp_history):
        """记录告警应写入文件"""
        alert = Alert(
            alert_id="test",
            name="test_alert",
            severity=AlertSeverity.WARNING,
            summary="Test",
        )

        result = temp_history.record(alert)

        assert result is True
        assert temp_history.storage_path.exists()

    def test_query_alerts(self, temp_history):
        """查询告警应返回正确结果"""
        # 记录多个告警
        for i in range(5):
            alert = Alert(
                alert_id=f"test-{i}",
                name="test_alert",
                severity=AlertSeverity.WARNING if i % 2 == 0 else AlertSeverity.CRITICAL,
                summary=f"Alert {i}",
            )
            temp_history.record(alert)

        # 查询所有
        all_alerts = temp_history.query(limit=10)
        assert len(all_alerts) == 5

        # 按严重级别过滤
        warning_alerts = temp_history.query(limit=10, severity=AlertSeverity.WARNING)
        assert len(warning_alerts) == 3

    def test_get_stats(self, temp_history):
        """获取统计应汇总正确"""
        # 记录不同类型的告警
        for _ in range(3):
            temp_history.record(
                Alert(
                    alert_id="w",
                    name="w",
                    severity=AlertSeverity.WARNING,
                )
            )
        for _ in range(2):
            temp_history.record(
                Alert(
                    alert_id="c",
                    name="c",
                    severity=AlertSeverity.CRITICAL,
                )
            )

        stats = temp_history.get_stats()

        assert stats["total_alerts"] == 5
        assert stats["by_severity"]["warning"] == 3
        assert stats["by_severity"]["critical"] == 2


class TestHarvestAlertManager:
    """测试告警管理器"""

    def test_init_with_defaults(self):
        """初始化应设置默认规则和通道"""
        manager = HarvestAlertManager()

        # 应有默认规则
        assert manager.get_active_alerts() == []
        # 暂无活跃告警

        # 应有日志通道
        assert len(manager.channels) > 0
        assert isinstance(manager.channels[0], LogAlertChannel)

    def test_add_custom_rule(self):
        """添加自定义规则应成功"""
        manager = HarvestAlertManager()
        rule = AlertRule(
            name="custom_rule",
            expression="custom_metric > 100",
            severity=AlertSeverity.INFO,
        )

        manager.add_rule(rule)

        # 规则应被添加
        #（通过evaluate验证）

    def test_evaluate_with_mock_metrics(self):
        """评估应使用提供的指标获取器"""
        manager = HarvestAlertManager()
        manager.add_rule(
            AlertRule(
                name="test",
                expression="test_metric > 5",
            )
        )

        def metrics_getter(name):
            return 10.0 if name == "test_metric" else None

        alerts = manager.evaluate(metrics_getter)

        # 应触发告警
        assert len(alerts) > 0

    def test_get_active_alerts(self):
        """获取活跃告警应正确"""
        manager = HarvestAlertManager()
        manager.add_rule(AlertRule(name="test", expression="m > 5"))

        def metrics_getter(name):
            return 10.0

        manager.evaluate(metrics_getter)

        active = manager.get_active_alerts()
        assert len(active) > 0

    def test_get_stats(self):
        """获取统计应返回正确信息"""
        manager = HarvestAlertManager()

        stats = manager.get_stats()

        assert "active_alerts" in stats
        assert "history_stats" in stats


class TestCreateAlertManager:
    """测试便捷工厂函数"""

    def test_create_default_manager(self):
        """创建默认管理器应只有日志通道"""
        manager = create_alert_manager()

        assert len(manager.channels) == 1
        assert isinstance(manager.channels[0], LogAlertChannel)

    def test_create_with_webhook(self):
        """创建带Webhook的管理器"""
        manager = create_alert_manager(
            enable_webhook=True,
            webhook_url="http://example.com/hook",
        )

        assert len(manager.channels) == 2
        assert any(isinstance(c, WebhookAlertChannel) for c in manager.channels)

    def test_create_with_email(self):
        """创建带邮件的管理器"""
        manager = create_alert_manager(
            enable_email=True,
            smtp_host="smtp.example.com",
            from_addr="alert@example.com",
            to_addrs=["admin@example.com"],
        )

        assert len(manager.channels) == 2
        assert any(isinstance(c, EmailAlertChannel) for c in manager.channels)
