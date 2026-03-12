from __future__ import annotations

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

from .models import RuleViolation, ViolationSeverity

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for violation_logger.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Violation Logger ≡ Module
# 内涵 ≝ {Violation, Logger}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ViolationLogger)}
# 功能 ⊢ {Violation_Logger, Init_Violation, Validate_Logger}
# =============================================================================


"""
违规审计日志记录器

职责:
1. 持久化违规记录
2. 提供查询 API
3. 导出审计报告
4. 支持审计追踪

存储：SQLite 数据库 (默认)
保留期：365 天 (可配置)
"""

_log = logging.getLogger(__name__)

class ViolationLogger(BaseMembrane):
    """
    违规审计日志

    职责:
    1. 持久化违规记录
    2. 提供查询 API
    3. 导出审计报告
    4. 支持审计追踪

    存储：SQLite 数据库 (默认)
    保留期：365 天 (可配置)
    """

    def __init__(self, db_path: str = str(ProjectPaths.get_db_path("immunity", "violations.db"))):
        super().__init__()
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()

    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS violations (
                id TEXT PRIMARY KEY,
                rule_id TEXT NOT NULL,
                action_type TEXT,
                action_params TEXT,
                actor TEXT NOT NULL,
                violation_time TIMESTAMP NOT NULL,
                severity TEXT NOT NULL,
                message TEXT,
                context TEXT,
                handled INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_violations_time
            ON violations(violation_time)
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_violations_severity
            ON violations(severity)
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_violations_rule
            ON violations(rule_id)
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_violations_actor
            ON violations(actor)
        """
        )

        conn.commit()
        conn.close()

    def log(self, violation: RuleViolation):
        """
        记录违规日志

        Args:
            violation: 违规记录
        """
        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        # 序列化动作
        action_type = None
        action_params = None
        if violation.action:
            action_type = type(violation.action).__name__
            action_params = json.dumps(
                {
                    "type": violation.action.type,
                    "path": violation.action.path,
                    "actor": violation.action.actor,
                    "intent": violation.action.intent,
                }
            )

        cursor.execute(
            """
            INSERT INTO violations
            (id, rule_id, action_type, action_params, actor,
             violation_time, severity, message, context, handled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                violation.id,
                violation.rule_id,
                action_type,
                action_params,
                violation.actor,
                violation.violation_time.isoformat(),
                violation.severity.value,
                violation.message,
                json.dumps(violation.context),
                1 if violation.handled else 0,
            ),
        )

        conn.commit()
        conn.close()

    def get_history(
        self,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        severity: ViolationSeverity | None = None,
        actor: str | None = None,
        limit: int = 100,
    ) -> list[RuleViolation]:
        """
        获取历史违规记录

        Args:
            start_time: 开始时间
            end_time: 结束时间
            severity: 严重程度过滤
            actor: 执行者过滤
            limit: 返回数量限制

        Returns:
            违规记录列表
        """
        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        # 构建查询
        query = "SELECT * FROM violations WHERE 1=1"
        params = []

        if start_time:
            query += " AND violation_time >= ?"
            params.append(start_time.isoformat())

        if end_time:
            query += " AND violation_time <= ?"
            params.append(end_time.isoformat())

        if severity:
            query += " AND severity = ?"
            params.append(severity.value)

        if actor:
            query += " AND actor = ?"
            params.append(actor)

        query += " ORDER BY violation_time DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        # 转换为 RuleViolation 对象
        violations = []
        for row in rows:
            violation = RuleViolation(
                id=row[0],
                rule_id=row[1],
                actor=row[4],
                violation_time=datetime.fromisoformat(row[5]),
                severity=ViolationSeverity(row[6]),
                message=row[7] or "",
                context=json.loads(row[8]) if row[8] else {},
                handled=bool(row[9]),
            )
            violations.append(violation)

        return violations

    def get_statistics(
        self, start_time: datetime | None = None, end_time: datetime | None = None
    ) -> dict[str, Any]:
        """
        获取违规统计

        Args:
            start_time: 开始时间
            end_time: 结束时间

        Returns:
            统计数据字典
        """
        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        # 构建基础查询
        base_query = "SELECT COUNT(*) FROM violations WHERE 1=1"
        params = []

        if start_time:
            base_query += " AND violation_time >= ?"
            params.append(start_time.isoformat())

        if end_time:
            base_query += " AND violation_time <= ?"
            params.append(end_time.isoformat())

        stats = {
            "total": 0,
            "by_severity": {},
            "by_actor": {},
            "by_rule": {},
        }

        # 总数
        cursor.execute(base_query, params)
        stats["total"] = cursor.fetchone()[0]

        # 按严重程度统计
        severity_query = base_query.replace("COUNT(*)", "severity, COUNT(*)") + " GROUP BY severity"
        cursor.execute(severity_query, params)
        stats["by_severity"] = {
            ViolationSeverity(row[0]).value: row[1] for row in cursor.fetchall() if row[0]
        }

        # 按执行者统计
        actor_query = base_query.replace("COUNT(*)", "actor, COUNT(*)") + " GROUP BY actor"
        cursor.execute(actor_query, params)
        stats["by_actor"] = {row[0]: row[1] for row in cursor.fetchall() if row[0]}

        # 按规则统计
        rule_query = base_query.replace("COUNT(*)", "rule_id, COUNT(*)") + " GROUP BY rule_id"
        cursor.execute(rule_query, params)
        stats["by_rule"] = {row[0]: row[1] for row in cursor.fetchall() if row[0]}

        conn.close()
        return stats

    def export_audit_report(
        self, start_time: datetime, end_time: datetime, output_path: str
    ) -> str:
        """
        导出审计报告

        Args:
            start_time: 开始时间
            end_time: 结束时间
            output_path: 输出文件路径

        Returns:
            报告文件路径
        """
        violations = self.get_history(start_time=start_time, end_time=end_time, limit=10000)

        stats = self.get_statistics(start_time=start_time, end_time=end_time)

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        with open(output, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write("L0-Genome 规则违规审计报告\n")
            f.write("=" * 80 + "\n\n")

            f.write(f"报告期间：{start_time.isoformat()} 至 {end_time.isoformat()}\n")
            f.write(f"生成时间：{datetime.now().isoformat()}\n\n")

            f.write("-" * 80 + "\n")
            f.write("统计摘要\n")
            f.write("-" * 80 + "\n\n")

            f.write(f"总违规数：{stats['total']}\n\n")

            f.write("按严重程度:\n")
            for severity, count in stats["by_severity"].items():
                f.write(f"  {severity}: {count}\n")
            f.write("\n")

            f.write("按执行者:\n")
            for actor, count in stats["by_actor"].items():
                f.write(f"  {actor}: {count}\n")
            f.write("\n")

            f.write("-" * 80 + "\n")
            f.write("违规详情\n")
            f.write("-" * 80 + "\n\n")

            for violation in violations:
                f.write(f"ID: {violation.id}\n")
                f.write(f"时间：{violation.violation_time.isoformat()}\n")
                f.write(f"规则：{violation.rule_id}\n")
                f.write(f"执行者：{violation.actor}\n")
                f.write(f"严重程度：{violation.severity.value}\n")
                f.write(f"详情：{violation.message}\n")
                f.write(f"已处理：{'是' if violation.handled else '否'}\n")
                f.write("-" * 40 + "\n")

        return str(output)

    def mark_handled(self, violation_id: str):
        """标记违规为已处理"""
        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE violations SET handled = 1 WHERE id = ?
        """,
            (violation_id,),
        )

        conn.commit()
        conn.close()

    def cleanup_old_records(self, retention_days: int = 365):
        """清理过期记录"""
        from datetime import timedelta

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

        cutoff_time = datetime.now() - timedelta(days=retention_days)

        conn = sqlite3.connect(str(self._db_path))
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM violations
            WHERE violation_time < ? AND handled = 1
        """,
            (cutoff_time.isoformat(),),
        )

        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()

        return deleted_count
