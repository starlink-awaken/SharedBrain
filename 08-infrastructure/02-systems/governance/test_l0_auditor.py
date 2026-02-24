"""
L0 Auditor 测试套件

测试 L0 层审计器的所有核心功能:
1. 规则引擎评估
2. 违规检测
3. 告警系统
4. 认知回滚
5. 审计日志
"""

import asyncio
import hashlib
import os
import shutil
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
import sys

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from .rules_engine import (
        L0RulesEngine,
        Rule,
        RuleSeverity,
        RuleAction,
        FileOperation,
        OperationType,
        L0Violation,
        RuleEvaluation
    )

    from .l0_auditor_v2 import (
        L0Auditor,
        AuditLogger,
        AuditEvent,
        CognitiveRollback,
        EventBusSubscriber,
        create_l0_auditor
    )
except ImportError:
    from rules_engine import (
        L0RulesEngine,
        Rule,
        RuleSeverity,
        RuleAction,
        FileOperation,
        OperationType,
        L0Violation,
        RuleEvaluation
    )

    from l0_auditor_v2 import (
        L0Auditor,
        AuditLogger,
        AuditEvent,
        CognitiveRollback,
        EventBusSubscriber,
        create_l0_auditor
    )


class TestRuleSeverity(unittest.TestCase):
    """测试规则严重程度枚举"""

    def test_severity_values(self):
        """测试严重程度值"""
        self.assertEqual(RuleSeverity.LOW.value, "LOW")
        self.assertEqual(RuleSeverity.MEDIUM.value, "MEDIUM")
        self.assertEqual(RuleSeverity.HIGH.value, "HIGH")
        self.assertEqual(RuleSeverity.CRITICAL.value, "CRITICAL")


class TestRuleAction(unittest.TestCase):
    """测试规则动作枚举"""

    def test_action_values(self):
        """测试动作值"""
        self.assertEqual(RuleAction.ALLOW.value, "ALLOW")
        self.assertEqual(RuleAction.DENY.value, "DENY")
        self.assertEqual(RuleAction.AUDIT.value, "AUDIT")
        self.assertEqual(RuleAction.ROLLBACK.value, "ROLLBACK")


class TestRule(unittest.TestCase):
    """测试规则类"""

    def test_rule_matches(self):
        """测试规则路径匹配"""
        rule = Rule(
            id="TEST-R1",
            name="Test Rule",
            description="Test description",
            pattern=r".*prime-axiom\.md$",
            action=RuleAction.DENY,
            severity=RuleSeverity.CRITICAL
        )

        # 匹配测试
        self.assertTrue(rule.matches("02-heaven/01-being/prime-axiom.md"))
        self.assertTrue(rule.matches("prime-axiom.md"))
        self.assertTrue(rule.matches("some/path/prime-axiom.md"))

        # 不匹配测试
        self.assertFalse(rule.matches("02-heaven/01-being/cosmology.md"))
        self.assertFalse(rule.matches("README.md"))

    def test_rule_evaluate_authorized(self):
        """测试规则评估 - 授权用户"""
        rule = Rule(
            id="TEST-R2",
            name="Authorized Rule",
            description="Test with authorized actors",
            pattern=r"02-heaven/.*",
            action=RuleAction.DENY,
            severity=RuleSeverity.HIGH,
            allowed_actors=["@Prime", "@Sage"]
        )

        # 授权用户
        operation = FileOperation(
            id="op-1",
            actor="@Prime",
            path="02-heaven/01-being/cosmology.md",
            operation=OperationType.WRITE,
            timestamp=datetime.utcnow()
        )

        evaluation = rule.evaluate(operation)
        self.assertTrue(evaluation.allowed)
        self.assertEqual(evaluation.rule_id, "TEST-R2")

    def test_rule_evaluate_unauthorized(self):
        """测试规则评估 - 未授权用户"""
        rule = Rule(
            id="TEST-R3",
            name="Unauthorized Rule",
            description="Test with unauthorized actors",
            pattern=r"02-heaven/.*",
            action=RuleAction.DENY,
            severity=RuleSeverity.HIGH,
            allowed_actors=["@Prime"]
        )

        # 未授权用户
        operation = FileOperation(
            id="op-2",
            actor="RandomAgent",
            path="02-heaven/01-being/cosmology.md",
            operation=OperationType.WRITE,
            timestamp=datetime.utcnow()
        )

        evaluation = rule.evaluate(operation)
        self.assertFalse(evaluation.allowed)
        self.assertEqual(evaluation.severity, RuleSeverity.HIGH)


class TestFileOperation(unittest.TestCase):
    """测试文件操作类"""

    def test_from_event(self):
        """测试从事件创建操作对象"""
        event = {
            'id': 'evt-123',
            'sender': 'TestAgent',
            'payload': {
                'path': '02-heaven/01-being/prime-axiom.md',
                'actor': 'TestAgent',
                'intent': 'WRITE',
                'timestamp': datetime.utcnow().isoformat()
            }
        }

        operation = FileOperation.from_event(event)

        self.assertEqual(operation.id, 'evt-123')
        self.assertEqual(operation.actor, 'TestAgent')
        self.assertEqual(operation.path, '02-heaven/01-being/prime-axiom.md')
        self.assertEqual(operation.operation, OperationType.WRITE)

    def test_from_event_defaults(self):
        """测试从事件创建的默认值"""
        event = {
            'payload': {
                'path': 'test.md'
            }
        }

        operation = FileOperation.from_event(event)

        self.assertEqual(operation.actor, 'unknown')
        self.assertEqual(operation.operation, OperationType.READ)


class TestL0RulesEngine(unittest.TestCase):
    """测试 L0 规则引擎"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.engine = L0RulesEngine(base_path=self.temp_dir)

    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization(self):
        """测试引擎初始化"""
        self.assertGreater(len(self.engine.rules), 0)
        self.assertEqual(len(self.engine.violations), 0)

    def test_evaluate_prime_axiom(self):
        """测试元公理评估"""
        operation = FileOperation(
            id="op-1",
            actor="RandomAgent",
            path="02-heaven/01-being/prime-axiom.md",
            operation=OperationType.WRITE,
            timestamp=datetime.utcnow()
        )

        evaluations = self.engine.evaluate(operation)

        self.assertGreater(len(evaluations), 0)
        # 应该匹配 L0-R1 规则
        rule_ids = [e.rule_id for e in evaluations]
        self.assertIn("L0-R1", rule_ids)

    def test_evaluate_constitution(self):
        """测试宪法评估"""
        operation = FileOperation(
            id="op-2",
            actor="RandomAgent",
            path="01-philosophy/01-constitution/constitution.md",
            operation=OperationType.MODIFY,
            timestamp=datetime.utcnow()
        )

        evaluations = self.engine.evaluate(operation)

        rule_ids = [e.rule_id for e in evaluations]
        self.assertIn("L0-R2", rule_ids)

    def test_evaluate_authorized_actor(self):
        """测试授权用户评估"""
        operation = FileOperation(
            id="op-3",
            actor="@Prime",
            path="02-heaven/01-being/prime-axiom.md",
            operation=OperationType.READ,
            timestamp=datetime.utcnow()
        )

        evaluations = self.engine.evaluate(operation)
        # @Prime 是授权用户
        for eval in evaluations:
            if eval.rule_id == "L0-R1":
                self.assertTrue(eval.allowed)

    def test_is_allowed(self):
        """测试 is_allowed 方法"""
        # 未授权操作
        op1 = FileOperation(
            id="op-4",
            actor="BadActor",
            path="02-heaven/01-being/prime-axiom.md",
            operation=OperationType.DELETE,
            timestamp=datetime.utcnow()
        )
        self.assertFalse(self.engine.is_allowed(op1))

        # 授权操作
        op2 = FileOperation(
            id="op-5",
            actor="@Prime",
            path="README.md",
            operation=OperationType.WRITE,
            timestamp=datetime.utcnow()
        )
        self.assertTrue(self.engine.is_allowed(op2))

    def test_record_violation(self):
        """测试记录违规"""
        operation = FileOperation(
            id="op-6",
            actor="Violator",
            path="02-heaven/01-being/prime-axiom.md",
            operation=OperationType.DELETE,
            timestamp=datetime.utcnow()
        )

        evaluations = self.engine.evaluate(operation)
        violation = self.engine.record_violation(operation, evaluations)

        self.assertIsNotNone(violation)
        self.assertEqual(violation.actor, "Violator")
        self.assertEqual(violation.severity, RuleSeverity.CRITICAL)
        self.assertIn(violation, self.engine.violations)

    def test_compute_file_hash(self):
        """测试文件哈希计算"""
        test_file = Path(self.temp_dir) / "test.md"
        test_content = b"Test content for hashing"
        test_file.write_bytes(test_content)

        file_hash = self.engine.compute_file_hash(test_file)

        self.assertEqual(len(file_hash), 64)  # SHA256 是 64 个十六进制字符
        self.assertEqual(file_hash, hashlib.sha256(test_content).hexdigest())

    def test_snapshot_l0_files(self):
        """测试 L0 文件快照"""
        # 创建测试 L0 目录结构
        heaven_dir = Path(self.temp_dir) / "02-heaven" / "01-being"
        heaven_dir.mkdir(parents=True)

        prime_axiom = heaven_dir / "prime-axiom.md"
        prime_axiom.write_text("# Prime Axiom")

        snapshots = self.engine.snapshot_l0_files()

        self.assertGreater(len(snapshots), 0)
        self.assertIn("02-heaven/01-being/prime-axiom.md", snapshots)

    def test_detect_changes(self):
        """测试变化检测"""
        # 创建初始快照
        test_file = Path(self.temp_dir) / "test.md"
        test_file.write_text("Initial content")

        initial_snapshot = {"test.md": self.engine.compute_file_hash(test_file)}
        self.engine.file_hashes = initial_snapshot

        # 修改文件
        test_file.write_text("Modified content")
        current_snapshot = {"test.md": self.engine.compute_file_hash(test_file)}

        changes = self.engine.detect_changes(current_snapshot)

        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]['change_type'], 'MODIFIED')

    def test_export_rules(self):
        """测试规则导出"""
        export = self.engine.export_rules()

        self.assertIn('rules_count', export)
        self.assertIn('rules', export)
        self.assertGreater(export['rules_count'], 0)
        self.assertEqual(len(export['rules']), export['rules_count'])

    def test_get_violations_report(self):
        """测试违规报告"""
        # 先记录一个违规
        operation = FileOperation(
            id="op-7",
            actor="TestViolator",
            path="02-heaven/prime-axiom.md",
            operation=OperationType.DELETE,
            timestamp=datetime.utcnow()
        )
        evaluations = self.engine.evaluate(operation)
        self.engine.record_violation(operation, evaluations)

        report = self.engine.get_violations_report()

        self.assertIn('total_violations', report)
        self.assertGreater(report['total_violations'], 0)
        self.assertIn('by_severity', report)
        self.assertIn('by_actor', report)


class TestAuditLogger(unittest.TestCase):
    """测试审计日志记录器"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_audit.db")
        self.logger = AuditLogger(db_path=self.db_path)

    def tearDown(self):
        """清理测试环境"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_init_db(self):
        """测试数据库初始化"""
        # 数据库应该创建了所有表
        import sqlite3
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

        self.assertIn('audit_events', tables)
        self.assertIn('violations', tables)
        self.assertIn('rollbacks', tables)
        self.assertIn('file_snapshots', tables)

        conn.close()

    def test_log_event(self):
        """测试记录事件"""
        event = AuditEvent(
            id="evt-1",
            timestamp=datetime.utcnow().isoformat(),
            event_type="FILE_ACCESS",
            actor="TestActor",
            target="test.md",
            details={"operation": "WRITE"},
            severity="INFO"
        )

        self.logger.log_event(event)

        # 验证记录已保存
        events = self.logger.get_violations()  # 应该有查询方法

    def test_log_violation(self):
        """测试记录违规"""
        violation = L0Violation(
            id="VIO-1",
            timestamp=datetime.utcnow(),
            actor="BadActor",
            action="DELETE",
            target="prime-axiom.md",
            rule_id="L0-R1",
            severity=RuleSeverity.CRITICAL,
            event_id="evt-1",
            description="Test violation"
        )

        self.logger.log_violation(violation)

        # 查询验证
        violations = self.logger.get_violations()
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]['actor'], "BadActor")

    def test_get_violations_filtering(self):
        """测试违规查询过滤"""
        # 记录多个违规
        for i, actor in enumerate(["Actor1", "Actor2", "Actor1"]):
            violation = L0Violation(
                id=f"VIO-{i}",
                timestamp=datetime.utcnow() - timedelta(hours=i),
                actor=actor,
                action="MODIFY",
                target=f"file{i}.md",
                rule_id="L0-R1",
                severity=RuleSeverity.HIGH if i % 2 == 0 else RuleSeverity.MEDIUM,
                event_id=f"evt-{i}",
                description=f"Test violation {i}"
            )
            self.logger.log_violation(violation)

        # 按演员过滤
        actor1_violations = self.logger.get_violations(actor="Actor1")
        self.assertEqual(len(actor1_violations), 2)

        # 按严重程度过滤
        high_violations = self.logger.get_violations(severity="CRITICAL")

        # 限制测试
        limited = self.logger.get_violations(limit=1)
        self.assertEqual(len(limited), 1)

    def test_get_audit_report(self):
        """测试审计报告"""
        report = self.logger.get_audit_report(hours=24)

        self.assertIn('report_period_hours', report)
        self.assertIn('generated_at', report)
        self.assertIn('event_statistics', report)
        self.assertIn('violation_statistics', report)

    def test_save_snapshot(self):
        """测试保存快照"""
        snapshots = {
            "file1.md": "hash1",
            "file2.md": "hash2"
        }

        self.logger.save_snapshot(snapshots)

        # 应该保存成功，不抛出异常


class TestEventBusSubscriber(unittest.TestCase):
    """测试事件总线订阅器"""

    def test_init_without_event_bus(self):
        """测试没有事件总线时的初始化"""
        subscriber = EventBusSubscriber(event_bus=None)
        self.assertIsNone(subscriber.event_bus)

    def test_init_with_event_bus(self):
        """测试有事件总线时的初始化"""
        mock_bus = Mock()
        subscriber = EventBusSubscriber(event_bus=mock_bus)
        self.assertEqual(subscriber.event_bus, mock_bus)

    def test_subscribe_with_standard_api(self):
        """测试使用标准 API 订阅"""
        mock_bus = Mock()
        mock_sub = Mock()
        mock_bus.subscribe.return_value = mock_sub

        subscriber = EventBusSubscriber(event_bus=mock_bus)
        callback = lambda x: x
        subscriber.subscribe("test.topic", callback)

        mock_bus.subscribe.assert_called_once_with("test.topic", callback)
        self.assertIn(mock_sub, subscriber.subscriptions)

    def test_publish_with_standard_api(self):
        """测试使用标准 API 发布"""
        mock_bus = Mock()
        subscriber = EventBusSubscriber(event_bus=mock_bus)

        message = {"key": "value"}
        subscriber.publish("test.topic", message)

        mock_bus.publish.assert_called_once_with("test.topic", message)

    def test_publish_with_emit_api(self):
        """测试使用 emit API 发布"""
        mock_bus = Mock()
        delattr(mock_bus, 'publish')  # 移除 publish 方法
        mock_bus.emit = Mock()

        subscriber = EventBusSubscriber(event_bus=mock_bus)
        message = {"key": "value"}
        subscriber.publish("test.topic", message)

        mock_bus.emit.assert_called_once_with("test.topic", message)


class TestL0Auditor(unittest.TestCase):
    """测试 L0 审计器"""

    def setUp(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_l0_audit.db")

        # 创建 mock 事件总线
        self.mock_event_bus = Mock()

        # 创建审计器
        self.auditor = L0Auditor(
            event_bus=self.mock_event_bus,
            base_path=self.temp_dir,
            db_path=self.db_path,
            check_interval=0.1  # 快速检查用于测试
        )

    def tearDown(self):
        """清理测试环境"""
        self.auditor.stop()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.auditor.rules_engine)
        self.assertIsNotNone(self.auditor.audit_logger)
        self.assertIsNotNone(self.auditor.event_subscriber)
        self.assertFalse(self.auditor.running)

    def test_start_stop(self):
        """测试启动和停止"""
        self.auditor.start()
        self.assertTrue(self.auditor.running)

        self.auditor.stop()
        self.assertFalse(self.auditor.running)

    def test_is_l0_path(self):
        """测试 L0 路径识别"""
        # L0 目录路径
        self.assertTrue(self.auditor._is_l0_path("02-heaven/test.md"))
        self.assertTrue(self.auditor._is_l0_path("00-origin/test.md"))
        self.assertTrue(self.auditor._is_l0_path("01-philosophy/test.md"))

        # 关键文件
        self.assertTrue(self.auditor._is_l0_path("prime-axiom.md"))
        self.assertTrue(self.auditor._is_l0_path("02-heaven/prime-axiom.md"))
        self.assertTrue(self.auditor._is_l0_path("constitution.md"))

        # 非 L0 路径
        self.assertFalse(self.auditor._is_l0_path("03-earth/test.md"))
        self.assertFalse(self.auditor._is_l0_path("README.md"))

    def test_get_evaluation_severity(self):
        """测试评估严重程度获取"""
        evaluations = [
            RuleEvaluation(
                rule_id="L0-R1",
                rule_name="Test",
                allowed=True,
                action=RuleAction.ALLOW,
                severity=RuleSeverity.LOW,
                message="OK"
            ),
            RuleEvaluation(
                rule_id="L0-R2",
                rule_name="Test",
                allowed=False,
                action=RuleAction.DENY,
                severity=RuleSeverity.CRITICAL,
                message="DENY"
            )
        ]

        severity = self.auditor._get_evaluation_severity(evaluations)
        self.assertEqual(severity, "CRITICAL")

    def test_handle_violation(self):
        """测试违规处理"""
        violation = L0Violation(
            id="VIO-TEST-1",
            timestamp=datetime.utcnow(),
            actor="TestActor",
            action="DELETE",
            target="prime-axiom.md",
            rule_id="L0-R1",
            severity=RuleSeverity.CRITICAL,
            event_id="evt-1",
            description="Test violation"
        )

        self.auditor._handle_violation(violation)

        # 验证违规被记录
        self.assertIn(violation, self.auditor.violations)

        # 验证告警被触发
        self.mock_event_bus.publish.assert_called()

    def test_capture_snapshot(self):
        """测试快照捕获"""
        # 创建测试文件
        heaven_dir = Path(self.temp_dir) / "02-heaven" / "01-being"
        heaven_dir.mkdir(parents=True)
        (heaven_dir / "prime-axiom.md").write_text("# Prime Axiom")

        snapshots = self.auditor._capture_snapshot()

        self.assertGreater(len(snapshots), 0)
        self.assertIn("02-heaven/01-being/prime-axiom.md", snapshots)

    def test_get_statistics(self):
        """测试统计信息"""
        stats = self.auditor.get_statistics()

        self.assertIn('running', stats)
        self.assertIn('violations_count', stats)
        self.assertIn('rollbacks_count', stats)
        self.assertIn('rules_count', stats)
        self.assertEqual(stats['violations_count'], 0)
        self.assertEqual(stats['rollbacks_count'], 0)

    def test_on_violation_callback(self):
        """测试违规回调"""
        callback_called = []

        def callback(violation):
            callback_called.append(violation)

        self.auditor.on_violation(callback)

        violation = L0Violation(
            id="VIO-CB-1",
            timestamp=datetime.utcnow(),
            actor="CBActor",
            action="MODIFY",
            target="test.md",
            rule_id="L0-R1",
            severity=RuleSeverity.HIGH,
            event_id="evt-cb",
            description="Callback test"
        )

        self.auditor._handle_violation(violation)

        self.assertEqual(len(callback_called), 1)
        self.assertEqual(callback_called[0].actor, "CBActor")

    def test_on_rollback_callback(self):
        """测试回滚回调"""
        callback_called = []

        def callback(rollback):
            callback_called.append(rollback)

        self.auditor.on_rollback(callback)

        rollback = CognitiveRollback(
            id="RB-CB-1",
            violation_id="VIO-CB-1",
            timestamp=datetime.utcnow().isoformat(),
            actor="CBActor",
            target_path="test.md",
            backup_path=None,
            rollback_status="COMPLETED",
            rollback_result="Success"
        )

        self.auditor.rollbacks.append(rollback)
        for cb in self.auditor._on_rollback_callbacks:
            cb(rollback)

        self.assertEqual(len(callback_called), 1)


class TestCreateL0Auditor(unittest.TestCase):
    """测试工厂函数"""

    def test_create_l0_auditor(self):
        """测试创建审计器"""
        mock_bus = Mock()
        auditor = create_l0_auditor(
            event_bus=mock_bus,
            base_path="/tmp",
            enable_monitoring=True
        )

        self.assertIsInstance(auditor, L0Auditor)
        self.assertEqual(auditor.check_interval, 1.0)

    def test_create_l0_auditor_no_monitoring(self):
        """测试创建无监控审计器"""
        auditor = create_l0_auditor(
            event_bus=None,
            base_path="/tmp",
            enable_monitoring=False
        )

        self.assertEqual(auditor.check_interval, 60.0)


class TestCognitiveRollback(unittest.TestCase):
    """测试认知回滚"""

    def test_rollback_to_dict(self):
        """测试回滚转字典"""
        rollback = CognitiveRollback(
            id="RB-1",
            violation_id="VIO-1",
            timestamp=datetime.utcnow().isoformat(),
            actor="TestActor",
            target_path="test.md",
            backup_path="/backup/test.md",
            rollback_status="COMPLETED",
            rollback_result="Success"
        )

        result = rollback.to_dict()

        self.assertEqual(result['id'], "RB-1")
        self.assertEqual(result['violation_id'], "VIO-1")
        self.assertEqual(result['rollback_status'], "COMPLETED")


class TestAuditEvent(unittest.TestCase):
    """测试审计事件"""

    def test_event_to_dict(self):
        """测试事件转字典"""
        event = AuditEvent(
            id="AE-1",
            timestamp=datetime.utcnow().isoformat(),
            event_type="FILE_ACCESS",
            actor="TestActor",
            target="test.md",
            details={"key": "value"},
            severity="WARNING"
        )

        result = event.to_dict()

        self.assertEqual(result['id'], "AE-1")
        self.assertEqual(result['event_type'], "FILE_ACCESS")
        self.assertEqual(result['details'], {"key": "value"})


class TestIntegration(unittest.TestCase):
    """集成测试"""

    def setUp(self):
        """设置集成测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "integration_test.db")

        # 创建测试 L0 目录
        heaven_dir = Path(self.temp_dir) / "02-heaven" / "01-being"
        heaven_dir.mkdir(parents=True)
        (heaven_dir / "prime-axiom.md").write_text("# Prime Axiom")

        self.mock_event_bus = Mock()
        self.auditor = L0Auditor(
            event_bus=self.mock_event_bus,
            base_path=self.temp_dir,
            db_path=self.db_path
        )

    def tearDown(self):
        """清理环境"""
        self.auditor.stop()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_full_violation_workflow(self):
        """测试完整的违规处理流程"""
        self.auditor.start()

        # 模拟未授权的文件修改事件
        event = {
            'id': 'evt-integration-1',
            'sender': 'BadActor',
            'payload': {
                'path': '02-heaven/01-being/prime-axiom.md',
                'actor': 'BadActor',
                'intent': 'WRITE',
                'timestamp': datetime.utcnow().isoformat()
            }
        }

        # 触发事件处理
        self.auditor._on_filesystem_event(event)

        # 等待一小段时间让异步任务完成
        time.sleep(0.5)

        # 验证违规被检测
        self.assertGreater(len(self.auditor.violations), 0)
        violation = self.auditor.violations[0]
        self.assertEqual(violation.actor, "BadActor")
        self.assertEqual(violation.target, "02-heaven/01-being/prime-axiom.md")

        # 验证告警被触发
        self.mock_event_bus.publish.assert_called()

        self.auditor.stop()


if __name__ == '__main__':
    unittest.main()
