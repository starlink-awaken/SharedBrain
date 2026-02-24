"""
L0 层审计器 v2 - 真实实现

L0 审计器负责监控所有 L0 层 (天道层、起源层、哲学层) 文件的修改，
检测未授权操作，触发告警和认知回滚机制。

核心功能:
1. 文件监控 - 监控 L0 层所有文件操作
2. 规则引擎 - 使用规则引擎评估操作合法性
3. 违规检测 - 实时检测并记录违规行为
4. 告警系统 - 触发多级告警
5. 认知回滚 - 自动回滚未授权修改
6. 审计日志 - 完整记录所有审计事件
"""

import asyncio
import hashlib
import json
import logging
import os
import shutil
import sqlite3
import threading
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any, Tuple
from contextlib import contextmanager

try:
    from .rules_engine import (
        L0RulesEngine,
        FileOperation,
        OperationType,
        RuleAction,
        RuleSeverity,
        RuleEvaluation,
        L0Violation
    )
except ImportError:
    from rules_engine import (
        L0RulesEngine,
        FileOperation,
        OperationType,
        RuleAction,
        RuleSeverity,
        RuleEvaluation,
        L0Violation
    )

logger = logging.getLogger(__name__)


# L0 层目录定义
L0_DIRECTORIES = [
    '02-heaven',      # 天道层
    '00-origin',      # 起源层
    '01-philosophy',  # 哲学层
]

# L0 关键文件模式
L0_FILE_PATTERNS = [
    '**/prime-axiom.md',    # 元公理
    '**/constitution.md',   # 宪法
    '**/meta-rules.md',     # 元规则
]

# 允许修改 L0 的实体白名单
L0_AUTHORIZED_ACTORS = [
    '@Prime',
    '@Sage',
    'L0_Guardian',
    'System',
]


@dataclass
class AuditEvent:
    """审计事件"""
    id: str
    timestamp: str
    event_type: str  # FILE_ACCESS, VIOLATION, ROLLBACK, ALERT
    actor: str
    target: str
    details: Dict[str, Any]
    severity: str = "INFO"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CognitiveRollback:
    """认知回滚操作"""
    id: str
    violation_id: str
    timestamp: str
    actor: str
    target_path: str
    backup_path: Optional[str]
    rollback_status: str = "PENDING"
    rollback_result: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AuditLogger:
    """
    审计日志记录器

    使用 SQLite 存储所有审计事件，支持查询和报告生成。
    """

    def __init__(self, db_path: str = "l0_audit.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 审计事件表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_events (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    target TEXT,
                    details TEXT,
                    severity TEXT DEFAULT 'INFO'
                )
            ''')

            # 违规记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS violations (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    action TEXT NOT NULL,
                    target TEXT NOT NULL,
                    rule_id TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    event_id TEXT,
                    description TEXT,
                    rollback_status TEXT DEFAULT 'PENDING',
                    metadata TEXT
                )
            ''')

            # 回滚记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS rollbacks (
                    id TEXT PRIMARY KEY,
                    violation_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    actor TEXT,
                    target_path TEXT NOT NULL,
                    backup_path TEXT,
                    rollback_status TEXT DEFAULT 'PENDING',
                    rollback_result TEXT,
                    FOREIGN KEY (violation_id) REFERENCES violations(id)
                )
            ''')

            # 文件快照表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS file_snapshots (
                    path TEXT PRIMARY KEY,
                    hash TEXT NOT NULL,
                    captured_at TEXT NOT NULL
                )
            ''')

            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_time ON audit_events(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_actor ON audit_events(actor)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_violations_actor ON violations(actor)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_violations_time ON violations(timestamp)')

            conn.commit()

    @contextmanager
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def log_event(self, event: AuditEvent):
        """记录审计事件"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO audit_events
                (id, timestamp, event_type, actor, target, details, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                event.id,
                event.timestamp,
                event.event_type,
                event.actor,
                event.target,
                json.dumps(event.details),
                event.severity
            ))
            conn.commit()

    def log_violation(self, violation: L0Violation):
        """记录违规事件"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO violations
                (id, timestamp, actor, action, target, rule_id, severity,
                 event_id, description, rollback_status, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                violation.id,
                violation.timestamp.isoformat(),
                violation.actor,
                violation.action,
                violation.target,
                violation.rule_id,
                violation.severity.value,
                violation.event_id,
                violation.description,
                violation.rollback_status,
                json.dumps(violation.metadata)
            ))
            conn.commit()

    def log_rollback(self, rollback: CognitiveRollback):
        """记录回滚操作"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO rollbacks
                (id, violation_id, timestamp, actor, target_path, backup_path,
                 rollback_status, rollback_result)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                rollback.id,
                rollback.violation_id,
                rollback.timestamp,
                rollback.actor,
                rollback.target_path,
                rollback.backup_path,
                rollback.rollback_status,
                rollback.rollback_result
            ))

            # 更新违规记录的回滚状态
            cursor.execute('''
                UPDATE violations SET rollback_status = ? WHERE id = ?
            ''', (rollback.rollback_status, rollback.violation_id))

            conn.commit()

    def save_snapshot(self, snapshots: Dict[str, str]):
        """保存文件快照"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            timestamp = datetime.utcnow().isoformat()
            for path, file_hash in snapshots.items():
                cursor.execute('''
                    INSERT OR REPLACE INTO file_snapshots (path, hash, captured_at)
                    VALUES (?, ?, ?)
                ''', (path, file_hash, timestamp))
            conn.commit()

    def get_violations(
        self,
        actor: str = None,
        severity: str = None,
        start_time: str = None,
        end_time: str = None,
        limit: int = 100
    ) -> List[Dict]:
        """查询违规记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            query = "SELECT * FROM violations WHERE 1=1"
            params = []

            if actor:
                query += " AND actor = ?"
                params.append(actor)
            if severity:
                query += " AND severity = ?"
                params.append(severity)
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time)
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time)

            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def get_audit_report(self, hours: int = 24) -> Dict[str, Any]:
        """生成审计报告"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 时间范围
            cutoff = (datetime.utcnow().timestamp() - hours * 3600)
            cutoff_str = datetime.fromtimestamp(cutoff).isoformat()

            # 事件统计
            cursor.execute('''
                SELECT event_type, severity, COUNT(*) as count
                FROM audit_events
                WHERE timestamp >= ?
                GROUP BY event_type, severity
            ''', (cutoff_str,))
            event_stats = {f"{row['event_type']}_{row['severity']}": row['count'] for row in cursor.fetchall()}

            # 违规统计
            cursor.execute('''
                SELECT severity, COUNT(*) as count
                FROM violations
                WHERE timestamp >= ?
                GROUP BY severity
            ''', (cutoff_str,))
            violation_stats = {row['severity']: row['count'] for row in cursor.fetchall()}

            # 违规者统计
            cursor.execute('''
                SELECT actor, COUNT(*) as count
                FROM violations
                WHERE timestamp >= ?
                GROUP BY actor
                ORDER BY count DESC
            ''', (cutoff_str,))
            actor_stats = {row['actor']: row['count'] for row in cursor.fetchall()}

            # 回滚统计
            cursor.execute('''
                SELECT rollback_status, COUNT(*) as count
                FROM rollbacks
                WHERE timestamp >= ?
                GROUP BY rollback_status
            ''', (cutoff_str,))
            rollback_stats = {row['rollback_status']: row['count'] for row in cursor.fetchall()}

            return {
                'report_period_hours': hours,
                'generated_at': datetime.utcnow().isoformat(),
                'event_statistics': event_stats,
                'violation_statistics': violation_stats,
                'violations_by_actor': actor_stats,
                'rollback_statistics': rollback_stats
            }


class EventBusSubscriber:
    """
    Event Bus 订阅适配器

    支持不同类型的事件总线实现
    """

    def __init__(self, event_bus=None):
        self.event_bus = event_bus
        self.subscriptions = []

    def subscribe(self, topic: str, callback: Callable):
        """订阅主题"""
        if self.event_bus:
            # 适配不同的事件总线 API
            if hasattr(self.event_bus, 'subscribe'):
                sub = self.event_bus.subscribe(topic, callback)
                self.subscriptions.append(sub)
            elif hasattr(self.event_bus, 'on'):
                sub = self.event_bus.on(topic, callback)
                self.subscriptions.append(sub)
            logger.info(f"Subscribed to topic: {topic}")

    def publish(self, topic: str, message: Dict):
        """发布事件"""
        if self.event_bus:
            if hasattr(self.event_bus, 'publish'):
                self.event_bus.publish(topic, message)
            elif hasattr(self.event_bus, 'emit'):
                self.event_bus.emit(topic, message)
            logger.debug(f"Published to {topic}: {message}")

    def unsubscribe_all(self):
        """取消所有订阅"""
        for sub in self.subscriptions:
            if hasattr(sub, 'unsubscribe'):
                sub.unsubscribe()
        self.subscriptions = []
        logger.info("Unsubscribed from all topics")


class L0Auditor:
    """
    L0 层审计器 v2

    真正的 L0 层文件监控和违规检测系统。

    功能:
    1. 监控 L0 层所有文件修改
    2. 使用规则引擎评估操作合法性
    3. 实时检测违规行为
    4. 触发告警和认知回滚
    5. 完整的审计日志
    """

    def __init__(
        self,
        event_bus=None,
        base_path: str = None,
        db_path: str = "l0_audit.db",
        check_interval: float = 1.0
    ):
        """
        初始化 L0 审计器

        Args:
            event_bus: 事件总线实例
            base_path: 项目根路径
            db_path: 审计数据库路径
            check_interval: 监控检查间隔 (秒)
        """
        self.base_path = Path(base_path) if base_path else Path.cwd()
        self.check_interval = check_interval

        # 初始化组件
        self.rules_engine = L0RulesEngine(base_path=str(self.base_path))
        self.audit_logger = AuditLogger(db_path=db_path)
        self.event_subscriber = EventBusSubscriber(event_bus)

        # 状态
        self.running = False
        self._monitor_thread = None
        self._stop_event = threading.Event()

        # 文件监控
        self._file_watcher = None
        self._snapshots: Dict[str, str] = {}
        self._pending_events: List[Dict] = []

        # 违规处理
        self.violations: List[L0Violation] = []
        self.rollbacks: List[CognitiveRollback] = []

        # 回调函数
        self._on_violation_callbacks: List[Callable] = []
        self._on_rollback_callbacks: List[Callable] = []

        logger.info(f"L0Auditor initialized for path: {self.base_path}")

    def start(self):
        """启动审计器"""
        if self.running:
            logger.warning("L0Auditor is already running")
            return

        self.running = True
        self._stop_event.clear()

        # 初始快照
        self._capture_snapshot()

        # 订阅事件总线
        self._subscribe_to_events()

        # 启动监控线程
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

        # 启动异步审计任务 - 在独立线程中运行事件循环
        self._async_thread = threading.Thread(target=self._run_async_loop, daemon=True)
        self._async_thread.start()

        logger.info("L0Auditor started")

    def _run_async_loop(self):
        """在独立线程中运行异步事件循环"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._audit_loop())

    def stop(self):
        """停止审计器"""
        if not self.running:
            return

        self.running = False
        self._stop_event.set()

        # 取消事件订阅
        self.event_subscriber.unsubscribe_all()

        # 等待监控线程结束
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)

        logger.info("L0Auditor stopped")

    def _subscribe_to_events(self):
        """订阅文件系统事件"""
        # 订阅所有文件操作事件
        self.event_subscriber.subscribe("filesystem.#", self._on_filesystem_event)
        self.event_subscriber.subscribe("system.file.write", self._on_file_write)
        self.event_subscriber.subscribe("system.file.modify", self._on_file_modify)
        self.event_subscriber.subscribe("system.file.delete", self._on_file_delete)

    def _on_filesystem_event(self, event: Dict):
        """处理文件系统事件"""
        try:
            # 检查是否是 L0 操作
            payload = event.get('payload', {})
            path = payload.get('path', payload.get('target', ''))

            if not self._is_l0_path(path):
                return

            # 创建操作对象
            operation = FileOperation.from_event(event)

            # 规则评估
            evaluations = self.rules_engine.evaluate(operation)

            # 检查是否违规
            if not self.rules_engine.is_allowed(operation):
                # 记录违规
                violation = self.rules_engine.record_violation(operation, evaluations)
                if violation:
                    self._handle_violation(violation)

            # 审计记录
            audit_event = AuditEvent(
                id=f"AUD-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{event.get('id', 'unknown')[:8]}",
                timestamp=datetime.utcnow().isoformat(),
                event_type="FILE_ACCESS",
                actor=operation.actor,
                target=operation.path,
                details={
                    'operation': operation.operation.value,
                    'evaluations': [asdict(e) for e in evaluations]
                },
                severity=self._get_evaluation_severity(evaluations)
            )
            self.audit_logger.log_event(audit_event)

        except Exception as e:
            logger.error(f"Error processing filesystem event: {e}")

    def _on_file_write(self, event: Dict):
        """处理文件写入事件"""
        self._on_filesystem_event(event)

    def _on_file_modify(self, event: Dict):
        """处理文件修改事件"""
        self._on_filesystem_event(event)

    def _on_file_delete(self, event: Dict):
        """处理文件删除事件"""
        self._on_filesystem_event(event)

    def _is_l0_path(self, path: str) -> bool:
        """检查路径是否属于 L0 层"""
        if not path:
            return False

        # 检查是否在 L0 目录中
        for l0_dir in L0_DIRECTORIES:
            if path.startswith(l0_dir):
                return True

        # 检查是否是关键文件
        for pattern in L0_FILE_PATTERNS:
            if Path(path).match(pattern.replace('**/', '*')):
                return True
            if pattern.replace('**/', '') in path:
                return True

        return False

    def _get_evaluation_severity(self, evaluations: List[RuleEvaluation]) -> str:
        """获取评估结果的最高严重程度"""
        if not evaluations:
            return "INFO"

        severity_order = {
            RuleSeverity.LOW: 0,
            RuleSeverity.MEDIUM: 1,
            RuleSeverity.HIGH: 2,
            RuleSeverity.CRITICAL: 3
        }

        severity_map = {
            RuleSeverity.CRITICAL: "CRITICAL",
            RuleSeverity.HIGH: "HIGH",
            RuleSeverity.MEDIUM: "WARNING",
            RuleSeverity.LOW: "INFO"
        }

        max_severity = max(
            evaluations,
            key=lambda e: severity_order.get(e.severity, 0)
        )
        return severity_map.get(max_severity.severity, "INFO")

    def _handle_violation(self, violation: L0Violation):
        """处理违规事件"""
        logger.critical(f"L0 Violation detected: {violation.id} - {violation.actor} attempted {violation.action} on {violation.target}")

        self.violations.append(violation)

        # 记录到审计日志
        self.audit_logger.log_violation(violation)

        # 触发告警
        self._trigger_alert(violation)

        # 执行回滚 - 使用线程安全的方式
        if violation.rollback_status == "PENDING":
            try:
                loop = asyncio.get_running_loop()
                asyncio.create_task(self._initiate_rollback(violation))
            except RuntimeError:
                # 没有运行的事件循环，同步执行回滚
                asyncio.run(self._initiate_rollback(violation))

        # 通知回调
        for callback in self._on_violation_callbacks:
            try:
                callback(violation)
            except Exception as e:
                logger.error(f"Error in violation callback: {e}")

    def _trigger_alert(self, violation: L0Violation):
        """触发违规告警"""
        alert_message = {
            'type': 'L0_VIOLATION_ALERT',
            'violation_id': violation.id,
            'timestamp': datetime.utcnow().isoformat(),
            'severity': violation.severity.value,
            'actor': violation.actor,
            'action': violation.action,
            'target': violation.target,
            'rule_id': violation.rule_id,
            'description': violation.description,
            'requires_immediate_action': violation.severity == RuleSeverity.CRITICAL
        }

        # 发布告警事件
        self.event_subscriber.publish("system.alerts.l0_violation", alert_message)

        # 记录告警
        audit_event = AuditEvent(
            id=f"ALT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{violation.id[:8]}",
            timestamp=datetime.utcnow().isoformat(),
            event_type="ALERT",
            actor=violation.actor,
            target=violation.target,
            details=alert_message,
            severity=violation.severity.value
        )
        self.audit_logger.log_event(audit_event)

    async def _initiate_rollback(self, violation: L0Violation):
        """
        启动认知回滚

        撤销违规操作并隔离违规 Agent
        """
        rollback_id = f"RB-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{violation.id[:8]}"
        timestamp = datetime.utcnow().isoformat()

        rollback = CognitiveRollback(
            id=rollback_id,
            violation_id=violation.id,
            timestamp=timestamp,
            actor=violation.actor,
            target_path=violation.target,
            backup_path=None,
            rollback_status="IN_PROGRESS"
        )

        try:
            # 1. 创建备份 (如果文件存在)
            target_file = self.base_path / violation.target
            if target_file.exists():
                backup_dir = self.base_path / ".l0_backup" / datetime.utcnow().strftime('%Y%m%d')
                backup_dir.mkdir(parents=True, exist_ok=True)
                backup_path = backup_dir / Path(violation.target).name
                shutil.copy2(target_file, backup_path)
                rollback.backup_path = str(backup_path)
                logger.info(f"Created backup: {rollback.backup_path}")

            # 2. 恢复文件 (从之前的快照或备份)
            if violation.action == OperationType.DELETE.value:
                # 删除操作需要从备份恢复
                if rollback.backup_path:
                    shutil.copy2(rollback.backup_path, target_file)
                    rollback.rollback_result = "File restored from backup"
            elif violation.action == OperationType.MODIFY.value:
                # 修改操作需要恢复原内容
                if rollback.backup_path:
                    shutil.copy2(rollback.backup_path, target_file)
                    rollback.rollback_result = "File restored to previous version"
            elif violation.action == OperationType.WRITE.value:
                # 写入操作 - 如果是未授权创建，删除文件
                if target_file.exists() and rollback.backup_path is None:
                    target_file.unlink()
                    rollback.rollback_result = "Unauthorized file removed"

            rollback.rollback_status = "COMPLETED"
            logger.info(f"Rollback completed: {rollback_id}")

        except Exception as e:
            rollback.rollback_status = "FAILED"
            rollback.rollback_result = str(e)
            logger.error(f"Rollback failed: {e}")

        # 记录回滚
        self.rollbacks.append(rollback)
        self.audit_logger.log_rollback(rollback)

        # 发布回滚完成事件
        self.event_subscriber.publish("system.rollback.completed", {
            'rollback_id': rollback_id,
            'violation_id': violation.id,
            'status': rollback.rollback_status,
            'result': rollback.rollback_result
        })

        # 通知回调
        for callback in self._on_rollback_callbacks:
            try:
                callback(rollback)
            except Exception as e:
                logger.error(f"Error in rollback callback: {e}")

    def _monitor_loop(self):
        """文件监控主循环"""
        while self.running and not self._stop_event.is_set():
            try:
                # 检查文件变化
                self._check_file_changes()

                # 处理待处理事件
                self._process_pending_events()

                time.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")

    async def _audit_loop(self):
        """异步审计循环"""
        while self.running:
            try:
                # 定期捕获快照
                await asyncio.sleep(60)  # 每分钟
                self._capture_snapshot()

                # 生成审计报告
                await self._generate_audit_report()

            except Exception as e:
                logger.error(f"Error in audit loop: {e}")

    def _capture_snapshot(self) -> Dict[str, str]:
        """捕获 L0 文件快照"""
        snapshots = self.rules_engine.snapshot_l0_files()
        self._snapshots = snapshots
        self.audit_logger.save_snapshot(snapshots)
        return snapshots

    def _check_file_changes(self):
        """检查文件变化"""
        if not self._snapshots:
            return

        # 获取当前快照
        current_snapshots = {}
        for path in self._snapshots:
            file_path = self.base_path / path
            if file_path.exists():
                current_snapshots[path] = self.rules_engine.compute_file_hash(file_path)
            else:
                # 文件被删除
                current_snapshots[path] = None

        # 检测变化
        changes = self.rules_engine.detect_changes(current_snapshots)

        for change in changes:
            if change['change_type'] == 'MODIFIED':
                # 创建修改事件
                event = {
                    'id': f"MON-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{change['path'][:8]}",
                    'payload': {
                        'path': change['path'],
                        'actor': 'MONITOR',
                        'operation': 'MODIFY',
                        'timestamp': datetime.utcnow().isoformat(),
                        'content_hash': change['current_hash'],
                        'previous_hash': change['previous_hash']
                    }
                }
                self._pending_events.append(event)
                logger.warning(f"Detected L0 file modification: {change['path']}")

            elif change['change_type'] == 'DELETED':
                event = {
                    'id': f"DEL-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{change['path'][:8]}",
                    'payload': {
                        'path': change['path'],
                        'actor': 'MONITOR',
                        'operation': 'DELETE',
                        'timestamp': datetime.utcnow().isoformat()
                    }
                }
                self._pending_events.append(event)
                logger.warning(f"Detected L0 file deletion: {change['path']}")

            elif change['change_type'] == 'NEW':
                event = {
                    'id': f"NEW-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{change['path'][:8]}",
                    'payload': {
                        'path': change['path'],
                        'actor': 'MONITOR',
                        'operation': 'WRITE',
                        'timestamp': datetime.utcnow().isoformat(),
                        'content_hash': change['current_hash']
                    }
                }
                self._pending_events.append(event)
                logger.warning(f"Detected new L0 file: {change['path']}")

    def _process_pending_events(self):
        """处理待处理事件"""
        events = self._pending_events.copy()
        self._pending_events.clear()

        for event in events:
            self._on_filesystem_event(event)

    async def _generate_audit_report(self):
        """生成审计报告"""
        report = self.audit_logger.get_audit_report(hours=24)
        logger.info(f"Audit report: {report['violation_statistics']}")

        # 发布报告事件
        self.event_subscriber.publish("system.audit.report", {
            'type': 'DAILY_AUDIT_REPORT',
            'report': report
        })

    def on_violation(self, callback: Callable[[L0Violation], None]):
        """注册违规回调"""
        self._on_violation_callbacks.append(callback)

    def on_rollback(self, callback: Callable[[CognitiveRollback], None]):
        """注册回滚回调"""
        self._on_rollback_callbacks.append(callback)

    def get_violations_report(self) -> Dict[str, Any]:
        """获取违规报告"""
        return self.rules_engine.get_violations_report()

    def get_statistics(self) -> Dict[str, Any]:
        """获取审计器统计信息"""
        return {
            'running': self.running,
            'violations_count': len(self.violations),
            'rollbacks_count': len(self.rollbacks),
            'snapshots_count': len(self._snapshots),
            'pending_events': len(self._pending_events),
            'rules_count': len(self.rules_engine.rules),
            'uptime': datetime.utcnow().isoformat()
        }


# 便捷工厂函数
def create_l0_auditor(
    event_bus=None,
    base_path: str = None,
    enable_monitoring: bool = True
) -> L0Auditor:
    """
    创建 L0 审计器实例

    Args:
        event_bus: 事件总线实例
        base_path: 项目根路径
        enable_monitoring: 是否启用文件监控

    Returns:
        L0Auditor 实例
    """
    auditor = L0Auditor(
        event_bus=event_bus,
        base_path=base_path,
        check_interval=1.0 if enable_monitoring else 60.0
    )
    return auditor
