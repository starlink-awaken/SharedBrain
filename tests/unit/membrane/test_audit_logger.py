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
# Test Audit Logger ≡ Test
# 内涵 ≝ {Test, Audit, Logger}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAuditLogger)}
# 功能 ⊢ {Test_Audit, Audit_Logger, Logger_Init}
# =============================================================================

"""
AuditLogger 单元测试
"""

import json
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from nucleus.Z_Spore.membrane.audit_logger import AuditEvent, AuditEventType, AuditLogger


class TestAuditEventType:
    """AuditEventType 枚举测试"""

    def test_event_types_exist(self):
        """测试事件类型枚举存在"""
        assert AuditEventType.OPERATION_VALIDATED.value == "operation_validated"
        assert AuditEventType.CONSTRAINT_VIOLATION.value == "constraint_violation"
        assert AuditEventType.TRIGGER_EXECUTED.value == "trigger_executed"
        assert AuditEventType.HOOK_EXECUTED.value == "hook_executed"
        assert AuditEventType.SPEC_LOADED.value == "spec_loaded"
        assert AuditEventType.ACCESS_DENIED.value == "access_denied"


class TestAuditEvent:
    """AuditEvent 数据模型测试"""

    def test_audit_event_creation(self):
        """测试审计事件创建"""
        event = AuditEvent(
            id="audit_001",
            event_type=AuditEventType.OPERATION_VALIDATED,
            timestamp=datetime.now(),
            source="D_Execution",
            target="D_Memory",
            operation_id="op_001",
            details={"key": "value"},
            result="success",
        )

        assert event.id == "audit_001"
        assert event.event_type == AuditEventType.OPERATION_VALIDATED
        assert event.source == "D_Execution"
        assert event.result == "success"

    def test_audit_event_to_dict(self):
        """测试审计事件转字典"""
        event = AuditEvent(
            id="audit_002",
            event_type=AuditEventType.CONSTRAINT_VIOLATION,
            timestamp=datetime(2026, 3, 4, 10, 0, 0),
            source="D_Execution",
            target="D_Memory",
            operation_id="op_002",
        )

        event_dict = event.to_dict()

        assert event_dict["id"] == "audit_002"
        assert event_dict["event_type"] == "constraint_violation"
        assert event_dict["timestamp"] == "2026-03-04T10:00:00"

    def test_audit_event_from_dict(self):
        """测试从字典创建审计事件"""
        data = {
            "id": "audit_003",
            "event_type": "trigger_executed",
            "timestamp": "2026-03-04T11:00:00",
            "source": "D_Execution",
            "target": "D_Memory",
            "operation_id": "op_003",
            "result": "success",
        }

        event = AuditEvent.from_dict(data)

        assert event.id == "audit_003"
        assert event.event_type == AuditEventType.TRIGGER_EXECUTED
        assert event.result == "success"

    def test_audit_event_to_json(self):
        """测试审计事件转 JSON"""
        event = AuditEvent(
            id="audit_json",
            event_type=AuditEventType.SPEC_LOADED,
            timestamp=datetime(2026, 3, 4, 12, 0, 0),
            source="/path/to/spec",
            target="test_spec",
            operation_id="spec_load",
        )

        json_str = event.to_json()
        parsed = json.loads(json_str)

        assert parsed["id"] == "audit_json"
        assert parsed["event_type"] == "spec_loaded"

    def test_audit_event_from_json(self):
        """测试从 JSON 创建审计事件"""
        json_str = '{"id": "audit_json_in", "event_type": "access_denied", "timestamp": "2026-03-04T13:00:00", "source": "D_Execution", "target": "D_Memory", "operation_id": "op_004", "result": "failure", "details": {}, "metadata": {}}'

        event = AuditEvent.from_json(json_str)

        assert event.id == "audit_json_in"
        assert event.event_type == AuditEventType.ACCESS_DENIED
        assert event.result == "failure"


class TestAuditLogger:
    """AuditLogger 审计日志记录器测试"""

    @pytest.fixture
    def temp_log_dir(self):
        """创建临时日志目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def logger_no_persistence(self):
        """创建非持久化日志记录器"""
        return AuditLogger(enable_persistence=False)

    def test_logger_initialization(self, logger_no_persistence):
        """测试日志记录器初始化"""
        assert len(logger_no_persistence.get_all_events()) == 0
        assert logger_no_persistence._enable_persistence is False

    def test_logger_initialization_with_persistence(self, temp_log_dir):
        """测试持久化日志记录器初始化"""
        logger = AuditLogger(log_dir=temp_log_dir, enable_persistence=True)

        assert logger._enable_persistence is True
        assert logger._log_dir == Path(temp_log_dir)

    def test_log_event(self, logger_no_persistence):
        """测试记录事件"""
        event = AuditEvent(
            id="audit_test",
            event_type=AuditEventType.OPERATION_VALIDATED,
            timestamp=datetime.now(),
            source="D_Execution",
            target="D_Memory",
            operation_id="op_test",
        )

        logger_no_persistence.log(event)

        events = logger_no_persistence.get_all_events()
        assert len(events) == 1
        assert events[0].id == "audit_test"

    def test_log_operation_validated(self, logger_no_persistence):
        """测试记录操作验证事件"""
        logger_no_persistence.log_operation_validated(
            operation_id="op_validated",
            source="D_Execution",
            target="D_Memory",
            success=True,
            details={"duration_ms": 5},
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.OPERATION_VALIDATED)

        assert len(events) == 1
        assert events[0].operation_id == "op_validated"
        assert events[0].result == "success"

    def test_log_constraint_violation(self, logger_no_persistence):
        """测试记录约束违反事件"""
        logger_no_persistence.log_constraint_violation(
            operation_id="op_violation",
            source="D_Execution",
            target="D_Memory",
            constraint_id="MEM-001",
            message="Test violation",
            severity="error",
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.CONSTRAINT_VIOLATION)

        assert len(events) == 1
        assert events[0].details["constraint_id"] == "MEM-001"
        assert events[0].result == "failure"

    def test_log_trigger_executed(self, logger_no_persistence):
        """测试记录触发器执行事件"""
        logger_no_persistence.log_trigger_executed(
            trigger_id="TRG-001",
            source="D_Execution",
            target="D_Memory",
            success=True,
            result="triggered",
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.TRIGGER_EXECUTED)

        assert len(events) == 1
        assert events[0].details["result"] == "triggered"

    def test_log_hook_executed(self, logger_no_persistence):
        """测试记录钩子执行事件"""
        logger_no_persistence.log_hook_executed(
            hook_name="audit_logger", phase="on_access", operation_id="op_hook", success=True
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.HOOK_EXECUTED)

        assert len(events) == 1
        assert events[0].details["phase"] == "on_access"

    def test_log_spec_loaded(self, logger_no_persistence):
        """测试记录规范加载事件"""
        logger_no_persistence.log_spec_loaded(
            spec_name="test_spec", spec_version="1.0.0", spec_path="/path/to/spec.yaml"
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.SPEC_LOADED)

        assert len(events) == 1
        assert events[0].details["version"] == "1.0.0"

    def test_log_access_denied(self, logger_no_persistence):
        """测试记录访问拒绝事件"""
        logger_no_persistence.log_access_denied(
            operation_id="op_denied",
            source="D_Execution",
            target="D_Memory",
            reason="No permission",
        )

        events = logger_no_persistence.get_events(event_type=AuditEventType.ACCESS_DENIED)

        assert len(events) == 1
        assert events[0].details["reason"] == "No permission"

    def test_get_events_filter_by_type(self, logger_no_persistence):
        """测试按类型过滤事件"""
        logger_no_persistence.log_operation_validated("op1", "src1", "tgt1", True)
        logger_no_persistence.log_constraint_violation(
            "op2", "src2", "tgt2", "MEM-001", "violation"
        )
        logger_no_persistence.log_operation_validated("op3", "src3", "tgt3", True)

        # 只获取操作验证事件
        events = logger_no_persistence.get_events(event_type=AuditEventType.OPERATION_VALIDATED)
        assert len(events) == 2

        # 只获取约束违反事件
        events = logger_no_persistence.get_events(event_type=AuditEventType.CONSTRAINT_VIOLATION)
        assert len(events) == 1

    def test_get_events_filter_by_result(self, logger_no_persistence):
        """测试按结果过滤事件"""
        logger_no_persistence.log_operation_validated("op1", "src1", "tgt1", True)
        logger_no_persistence.log_operation_validated("op2", "src2", "tgt2", False)
        logger_no_persistence.log_operation_validated("op3", "src3", "tgt3", True)

        # 只获取成功事件
        events = logger_no_persistence.get_events(result="success")
        assert len(events) == 2

        # 只获取失败事件
        events = logger_no_persistence.get_events(result="failure")
        assert len(events) == 1

    def test_get_events_filter_by_time(self, logger_no_persistence):
        """测试按时间过滤事件"""
        now = datetime.now()
        past = now - timedelta(hours=1)

        # 手动创建带时间戳的事件
        event1 = AuditEvent(
            id="event_past",
            event_type=AuditEventType.OPERATION_VALIDATED,
            timestamp=past,
            source="src",
            target="tgt",
            operation_id="op1",
        )
        event2 = AuditEvent(
            id="event_now",
            event_type=AuditEventType.OPERATION_VALIDATED,
            timestamp=now,
            source="src",
            target="tgt",
            operation_id="op2",
        )

        logger_no_persistence.log(event1)
        logger_no_persistence.log(event2)

        # 只获取最近 30 分钟的事件
        events = logger_no_persistence.get_events(since=now - timedelta(minutes=30))
        assert len(events) == 1
        assert events[0].id == "event_now"

    def test_get_events_limit(self, logger_no_persistence):
        """测试事件数量限制"""
        for i in range(100):
            logger_no_persistence.log_operation_validated(f"op_{i}", "src", "tgt", True)

        events = logger_no_persistence.get_events(limit=10)
        assert len(events) == 10

    def test_clear_events(self, logger_no_persistence):
        """测试清除事件"""
        for i in range(10):
            logger_no_persistence.log_operation_validated(f"op_{i}", "src", "tgt", True)

        count = logger_no_persistence.clear_events()

        assert count == 10
        assert len(logger_no_persistence.get_all_events()) == 0

    def test_max_events_limit(self):
        """测试最大事件数量限制"""
        logger = AuditLogger(max_events=100, enable_persistence=False)

        for i in range(200):
            logger.log_operation_validated(f"op_{i}", "src", "tgt", True)

        events = logger.get_all_events()
        assert len(events) <= 100

    def test_persistence_write_event(self, temp_log_dir):
        """测试持久化写入事件"""
        logger = AuditLogger(log_dir=temp_log_dir, enable_persistence=True, max_events=100)

        logger.log_operation_validated(
            operation_id="op_persist", source="D_Execution", target="D_Memory", success=True
        )

        # 检查日志文件是否存在
        log_files = list(Path(temp_log_dir).glob("audit_*.jsonl"))
        assert len(log_files) >= 1

        # 检查文件内容
        with open(log_files[0]) as f:
            line = f.readline()
            event_data = json.loads(line)
            assert event_data["operation_id"] == "op_persist"

    def test_export_events(self, logger_no_persistence, tmp_path):
        """测试导出事件"""
        # 创建一些事件
        for i in range(5):
            logger_no_persistence.log_operation_validated(f"op_{i}", "src", "tgt", True)

        output_file = tmp_path / "exported_events.jsonl"
        count = logger_no_persistence.export_events(str(output_file))

        assert count == 5
        assert output_file.exists()

        # 验证导出内容
        with open(output_file) as f:
            lines = f.readlines()
            assert len(lines) == 5

    def test_export_events_filter_by_type(self, logger_no_persistence, tmp_path):
        """测试按类型导出事件"""
        logger_no_persistence.log_operation_validated("op1", "src", "tgt", True)
        logger_no_persistence.log_constraint_violation("op2", "src", "tgt", "MEM-001", "v")
        logger_no_persistence.log_operation_validated("op3", "src", "tgt", True)

        output_file = tmp_path / "exported_filtered.jsonl"
        count = logger_no_persistence.export_events(
            str(output_file), event_type=AuditEventType.OPERATION_VALIDATED
        )

        assert count == 2

    def test_concurrent_logging(self, logger_no_persistence):
        """测试并发记录事件"""
        import threading

        errors = []

        def log_events(thread_id):
            try:
                for i in range(50):
                    logger_no_persistence.log_operation_validated(
                        f"op_{thread_id}_{i}", "src", "tgt", True
                    )
            except Exception as e:  # noqa: BLE001
                errors.append((thread_id, str(e)))

        # 启动多个线程
        threads = []
        for i in range(5):
            t = threading.Thread(target=log_events, args=(i,))
            threads.append(t)
            t.start()

        # 等待所有线程完成
        for t in threads:
            t.join()

        # 检查结果
        assert len(errors) == 0, f"Concurrency errors: {errors}"

        # 验证事件总数
        events = logger_no_persistence.get_all_events()
        assert len(events) == 250  # 5 threads * 50 events
