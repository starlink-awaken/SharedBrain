# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# HarnessLogger ≡ Observable_Component
# 内涵 ≝ {Structured_Logging, JSON_Output, Event_Tracking}
# 外延 ≝ {l | l ∈ Z-Microkernel ∧ logs(l, SystemEvents)}
# 功能 ⊢ {LogEvents, TrackOperations, StructuredOutput, ExtraFields}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] STRUCTURED_LOGGING_COMPONENT"
Summary: "结构化日志记录器，输出JSON格式，支持Harness系统事件追踪"
Tags:
- logging
- structured
- json
- observability
- harness
---
"""
# 📝 B-OS Harness 结构化日志记录器 (Harness Logger v1.0.0)
# 目的: 提供JSON格式的结构化日志输出，支持专用事件方法和扩展字段

import json
import logging
import sys
import time
from datetime import datetime, timezone
from typing import Any, Optional, Dict, Union
from pathlib import Path


# =============================================================================
# 1. 结构化日志格式化器
# =============================================================================

class StructuredLogFormatter(logging.Formatter):
    """
    JSON格式的结构化日志格式化器
    
    将日志记录转换为JSON格式，包含标准字段和自定义extra字段
    
    Example Output:
        {
            "timestamp": "2024-01-15T10:30:00.123456+00:00",
            "level": "INFO",
            "logger": "harness.reshaper",
            "message": "Reshape operation completed",
            "source": {"file": "harness.py", "line": 42, "function": "reshape"},
            "event_type": "reshape",
            "duration_ms": 150.5,
            "extra": {"strategy": "compact", "tokens_saved": 1024}
        }
    """
    
    def __init__(
        self,
        indent: Optional[int] = None,
        default_extra: Optional[Dict[str, Any]] = None
    ):
        """
        初始化格式化器
        
        Args:
            indent: JSON缩进（None表示紧凑格式）
            default_extra: 默认添加到每个日志记录的额外字段
        """
        super().__init__()
        self.indent = indent
        self.default_extra = default_extra or {}
    
    def format(self, record: logging.LogRecord) -> str:
        """
        将日志记录格式化为JSON字符串
        
        Args:
            record: 日志记录对象
        
        Returns:
            JSON格式的日志字符串
        """
        # 基础日志结构
        log_data = {
            "timestamp": self._format_timestamp(record.created),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "source": {
                "file": record.pathname,
                "line": record.lineno,
                "function": record.funcName,
            },
        }
        
        # 添加异常信息（如果有）
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # 添加栈信息（如果有）
        if record.stack_info:
            log_data["stack"] = record.stack_info
        
        # 合并默认extra字段
        extra_data = dict(self.default_extra)
        
        # 从record中提取extra字段（非标准属性）
        standard_attrs = {
            'name', 'msg', 'args', 'levelname', 'levelno', 'pathname',
            'filename', 'module', 'exc_info', 'exc_text', 'stack_info',
            'lineno', 'funcName', 'created', 'msecs', 'relativeCreated',
            'thread', 'threadName', 'processName', 'process', 'getMessage'
        }
        
        for attr, value in record.__dict__.items():
            if attr not in standard_attrs and not attr.startswith('_'):
                extra_data[attr] = value
        
        # 如果有extra字段，添加到日志
        if extra_data:
            log_data["extra"] = extra_data
        
        # 输出JSON
        return json.dumps(log_data, ensure_ascii=False, indent=self.indent, default=str)
    
    def _format_timestamp(self, timestamp: float) -> str:
        """格式化时间戳为ISO 8601格式"""
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        return dt.isoformat()


# =============================================================================
# 2. Harness 专用日志记录器
# =============================================================================

class HarnessLogger:
    """
    Harness系统专用结构化日志记录器
    
    提供针对Reshape、Snapshot、Rollback等操作的专用日志方法
    
    Example:
        logger = HarnessLogger("harness.reshaper")
        logger.reshape_event("completed", strategy="compact", tokens_saved=1024)
    """
    
    def __init__(
        self,
        name: str = "harness",
        level: int = logging.INFO,
        handler: Optional[logging.Handler] = None,
        default_extra: Optional[Dict[str, Any]] = None
    ):
        """
        初始化Harness日志记录器
        
        Args:
            name: 日志记录器名称
            level: 日志级别
            handler: 自定义日志处理器（None时使用StreamHandler）
            default_extra: 默认添加到每个日志的额外字段
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        self.logger.handlers = []  # 清除现有处理器
        
        # 创建处理器
        if handler is None:
            handler = logging.StreamHandler(sys.stdout)
        
        # 设置格式化器
        formatter = StructuredLogFormatter(default_extra=default_extra)
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        
        # 防止日志向上传播
        self.logger.propagate = False
        
        self.name = name
        self.default_extra = default_extra or {}
    
    def _log_with_extra(
        self,
        level: int,
        message: str,
        event_type: str,
        extra: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> None:
        """
        内部方法：记录带extra字段的日志
        
        Args:
            level: 日志级别
            message: 日志消息
            event_type: 事件类型标识
            extra: 额外字段字典
            **kwargs: 其他关键字参数作为extra字段
        """
        # 合并extra字段
        merged_extra = dict(self.default_extra)
        merged_extra["event_type"] = event_type
        if extra:
            merged_extra.update(extra)
        merged_extra.update(kwargs)
        
        # 创建LogRecord并记录
        self.logger.log(level, message, extra=merged_extra)
    
    # =========================================================================
    # 2.1 Reshape 事件方法
    # =========================================================================
    
    def reshape_event(
        self,
        status: str,
        strategy: Optional[str] = None,
        source_type: Optional[str] = None,
        tokens_saved: Optional[int] = None,
        duration_ms: Optional[float] = None,
        input_tokens: Optional[int] = None,
        output_tokens: Optional[int] = None,
        extra: Optional[Dict[str, Any]] = None,
        level: int = logging.INFO
    ) -> None:
        """
        记录Reshape操作事件
        
        Args:
            status: 状态 (started/completed/failed)
            strategy: 压缩策略
            source_type: 源数据类型
            tokens_saved: 节省的token数
            duration_ms: 操作耗时（毫秒）
            input_tokens: 输入token数
            output_tokens: 输出token数
            extra: 额外字段
            level: 日志级别
        """
        self._log_with_extra(
            level=level,
            message=f"Reshape operation {status}",
            event_type="reshape",
            extra=extra,
            status=status,
            strategy=strategy,
            source_type=source_type,
            tokens_saved=tokens_saved,
            duration_ms=duration_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
    
    # =========================================================================
    # 2.2 Snapshot 事件方法
    # =========================================================================
    
    def snapshot_event(
        self,
        action: str,
        snapshot_id: Optional[str] = None,
        storage_type: Optional[str] = None,
        size_bytes: Optional[int] = None,
        duration_ms: Optional[float] = None,
        parent_snapshot: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        extra: Optional[Dict[str, Any]] = None,
        level: int = logging.INFO
    ) -> None:
        """
        记录Snapshot操作事件
        
        Args:
            action: 操作类型 (created/loaded/deleted/listed)
            snapshot_id: Snapshot标识符
            storage_type: 存储类型 (memory/disk/redis)
            size_bytes: Snapshot大小
            duration_ms: 操作耗时（毫秒）
            parent_snapshot: 父Snapshot ID
            metadata: Snapshot元数据
            extra: 额外字段
            level: 日志级别
        """
        self._log_with_extra(
            level=level,
            message=f"Snapshot {action}",
            event_type="snapshot",
            extra=extra,
            action=action,
            snapshot_id=snapshot_id,
            storage_type=storage_type,
            size_bytes=size_bytes,
            duration_ms=duration_ms,
            parent_snapshot=parent_snapshot,
            metadata=metadata or {},
        )
    
    # =========================================================================
    # 2.3 Rollback 事件方法
    # =========================================================================
    
    def rollback_event(
        self,
        status: str,
        trigger: Optional[str] = None,
        agent_id: Optional[str] = None,
        from_snapshot: Optional[str] = None,
        to_snapshot: Optional[str] = None,
        affected_components: Optional[list] = None,
        duration_ms: Optional[float] = None,
        reason: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None,
        level: int = logging.INFO
    ) -> None:
        """
        记录Rollback操作事件
        
        Args:
            status: 状态 (initiated/completed/failed)
            trigger: 触发原因 (manual/auto/error)
            agent_id: 触发rollback的agent ID
            from_snapshot: 回滚前Snapshot
            to_snapshot: 回滚目标Snapshot
            affected_components: 受影响的组件列表
            duration_ms: 操作耗时（毫秒）
            reason: 回滚原因描述
            extra: 额外字段
            level: 日志级别
        """
        self._log_with_extra(
            level=level,
            message=f"Rollback {status}",
            event_type="rollback",
            extra=extra,
            status=status,
            trigger=trigger,
            agent_id=agent_id,
            from_snapshot=from_snapshot,
            to_snapshot=to_snapshot,
            affected_components=affected_components or [],
            duration_ms=duration_ms,
            reason=reason,
        )
    
    # =========================================================================
    # 2.4 Arena 事件方法
    # =========================================================================
    
    def arena_event(
        self,
        status: str,
        test_id: Optional[str] = None,
        test_type: Optional[str] = None,
        agent_count: Optional[int] = None,
        duration_ms: Optional[float] = None,
        passed: Optional[bool] = None,
        failures: Optional[list] = None,
        extra: Optional[Dict[str, Any]] = None,
        level: int = logging.INFO
    ) -> None:
        """
        记录Arena测试事件
        
        Args:
            status: 状态 (started/completed/failed)
            test_id: 测试标识符
            test_type: 测试类型
            agent_count: 参与的agent数量
            duration_ms: 测试耗时（毫秒）
            passed: 是否通过
            failures: 失败详情列表
            extra: 额外字段
            level: 日志级别
        """
        self._log_with_extra(
            level=level,
            message=f"Arena test {status}",
            event_type="arena",
            extra=extra,
            status=status,
            test_id=test_id,
            test_type=test_type,
            agent_count=agent_count,
            duration_ms=duration_ms,
            passed=passed,
            failures=failures or [],
        )
    
    # =========================================================================
    # 2.5 通用日志方法
    # =========================================================================
    
    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None, **kwargs) -> None:
        """记录DEBUG级别日志"""
        self._log_with_extra(logging.DEBUG, message, "generic", extra, **kwargs)
    
    def info(self, message: str, extra: Optional[Dict[str, Any]] = None, **kwargs) -> None:
        """记录INFO级别日志"""
        self._log_with_extra(logging.INFO, message, "generic", extra, **kwargs)
    
    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None, **kwargs) -> None:
        """记录WARNING级别日志"""
        self._log_with_extra(logging.WARNING, message, "generic", extra, **kwargs)
    
    def error(
        self,
        message: str,
        exc_info: bool = False,
        extra: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> None:
        """记录ERROR级别日志"""
        if exc_info:
            self.logger.exception(message, extra={**(extra or {}), **kwargs})
        else:
            self._log_with_extra(logging.ERROR, message, "generic", extra, **kwargs)
    
    def critical(self, message: str, extra: Optional[Dict[str, Any]] = None, **kwargs) -> None:
        """记录CRITICAL级别日志"""
        self._log_with_extra(logging.CRITICAL, message, "generic", extra, **kwargs)
    
    def log_event(
        self,
        event_type: str,
        source: str,
        metadata: Optional[Dict[str, Any]] = None,
        level: int = logging.INFO
    ) -> None:
        """
        记录通用事件（供 HarnessController 使用）
        
        Args:
            event_type: 事件类型标识
            source: 事件来源组件
            metadata: 事件元数据字典
            level: 日志级别
        """
        self._log_with_extra(
            level=level,
            message=f"Event: {event_type} from {source}",
            event_type=event_type,
            extra=metadata,
            source=source
        )
    
    # =========================================================================
    # 2.6 上下文管理器（用于追踪操作生命周期）
    # =========================================================================
    
    def operation_context(
        self,
        operation_name: str,
        event_type: str = "operation",
        extra: Optional[Dict[str, Any]] = None,
        log_start: bool = True,
        log_end: bool = True
    ):
        """
        操作上下文管理器，自动记录操作开始和结束
        
        Example:
            with logger.operation_context("heavy_computation", "compute"):
                result = compute()
        """
        return _OperationContext(self, operation_name, event_type, extra, log_start, log_end)


class _OperationContext:
    """操作上下文管理器实现"""
    
    def __init__(
        self,
        logger: HarnessLogger,
        operation_name: str,
        event_type: str,
        extra: Optional[Dict[str, Any]],
        log_start: bool,
        log_end: bool
    ):
        self.logger = logger
        self.operation_name = operation_name
        self.event_type = event_type
        self.extra = extra or {}
        self.log_start = log_start
        self.log_end = log_end
        self.start_time: Optional[float] = None
    
    def __enter__(self):
        self.start_time = time.perf_counter() * 1000
        if self.log_start:
            self.logger._log_with_extra(
                logging.INFO,
                f"Operation {self.operation_name} started",
                self.event_type,
                {**self.extra, "operation": self.operation_name, "phase": "start"}
            )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration_ms = (time.perf_counter() * 1000) - self.start_time if self.start_time else None
        
        if exc_type is not None:
            # 发生异常
            self.logger._log_with_extra(
                logging.ERROR,
                f"Operation {self.operation_name} failed",
                self.event_type,
                {
                    **self.extra,
                    "operation": self.operation_name,
                    "phase": "failed",
                    "duration_ms": duration_ms,
                    "error": str(exc_val),
                    "error_type": exc_type.__name__ if exc_type else None,
                }
            )
        elif self.log_end:
            # 正常完成
            self.logger._log_with_extra(
                logging.INFO,
                f"Operation {self.operation_name} completed",
                self.event_type,
                {
                    **self.extra,
                    "operation": self.operation_name,
                    "phase": "end",
                    "duration_ms": duration_ms,
                }
            )


# =============================================================================
# 3. 便捷工厂函数
# =============================================================================

def get_harness_logger(
    name: str = "harness",
    level: int = logging.INFO,
    output_file: Optional[Union[str, Path]] = None,
    default_extra: Optional[Dict[str, Any]] = None
) -> HarnessLogger:
    """
    获取配置好的HarnessLogger实例
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        output_file: 输出文件路径（None时输出到stdout）
        default_extra: 默认额外字段
    
    Returns:
        配置好的HarnessLogger实例
    """
    handler: logging.Handler
    
    if output_file:
        handler = logging.FileHandler(output_file)
    else:
        handler = logging.StreamHandler(sys.stdout)
    
    return HarnessLogger(
        name=name,
        level=level,
        handler=handler,
        default_extra=default_extra
    )


# =============================================================================
# 4. 导出清单
# =============================================================================

__all__ = [
    # 格式化器
    "StructuredLogFormatter",
    # 日志记录器
    "HarnessLogger",
    # 工厂函数
    "get_harness_logger",
]
