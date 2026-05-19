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
# Outcome Collector ≡ Module
# 内涵 ≝ {Outcome, Collector}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, OutcomeCollector)}
# 功能 ⊢ {Outcome_Collector, Init_Outcome, Validate_Collector}
# =============================================================================

"""
---
Type: OutcomeCollector
Layer: L2
Domain: D-Monitoring
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [outcome, feedback, evolution, learning]
---

结果收集器 - 自进化引擎的数据源

收集Agent执行结果、用户反馈、系统事件，为EvolutionAnalyzer提供分析数据
"""


import json
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any


class OutcomeStatus(StrEnum):
    """结果状态"""
    SUCCESS = "success"
    PARTIAL = "partial"  # 部分成功
    FAILURE = "failure"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class OutcomeCategory(StrEnum):
    """结果类别"""
    TASK_EXECUTION = "task_execution"
    GOVERNANCE_DECISION = "governance_decision"
    SECURITY_EVENT = "security_event"
    RESOURCE_USAGE = "resource_usage"
    USER_FEEDBACK = "user_feedback"


@dataclass
class Outcome:
    """执行结果记录

    自进化引擎的核心数据单元，记录一次执行/决策的完整上下文
    """
    outcome_id: str
    category: OutcomeCategory

    # 执行信息
    action: str              # 执行的动作/决策
    agent_id: str           # 执行Agent ID
    tenant_id: str          # 所属租户

    # 结果信息
    status: OutcomeStatus
    result: Any             # 执行结果（序列化）
    context: dict[str, Any] # 执行上下文

    # 性能指标
    duration_ms: int        # 执行耗时
    resource_usage: dict[str, float] = field(default_factory=dict)  # CPU/内存/IO

    # 反馈
    user_feedback: str | None = None  # 用户反馈（可选）
    feedback_score: int | None = None  # 用户评分 1-5

    # 元数据
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)


class OutcomeCollector:
    """结果收集器

    收集和存储Outcome，支持：
    - 实时收集
    - 批量查询
    - 趋势分析
    """

    def __init__(self, db_path: str = "./outcomes.db") -> None:
        """初始化收集器

        Args:
            db_path: SQLite数据库路径
        """
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS outcomes (
                    outcome_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    action TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    tenant_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT,
                    context TEXT,
                    duration_ms INTEGER,
                    resource_usage TEXT,
                    user_feedback TEXT,
                    feedback_score INTEGER,
                    timestamp TEXT NOT NULL,
                    metadata TEXT
                )
            """)

            # 创建索引
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tenant ON outcomes(tenant_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_agent ON outcomes(agent_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_category ON outcomes(category)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON outcomes(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_status ON outcomes(status)")

            conn.commit()

    def record(self, outcome: Outcome) -> bool:
        """记录结果

        Args:
            outcome: 要记录的结果

        Returns:
            是否成功记录
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """INSERT INTO outcomes
                       (outcome_id, category, action, agent_id, tenant_id, status,
                        result, context, duration_ms, resource_usage, user_feedback,
                        feedback_score, timestamp, metadata)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        outcome.outcome_id,
                        outcome.category.value,
                        outcome.action,
                        outcome.agent_id,
                        outcome.tenant_id,
                        outcome.status.value,
                        json.dumps(outcome.result, default=str),
                        json.dumps(outcome.context),
                        outcome.duration_ms,
                        json.dumps(outcome.resource_usage),
                        outcome.user_feedback,
                        outcome.feedback_score,
                        outcome.timestamp.isoformat(),
                        json.dumps(outcome.metadata)
                    )
                )
                conn.commit()
            return True
        except (sqlite3.Error, TypeError) as e:
            print(f"Failed to record outcome: {e}")
            return False

    def query(
        self,
        tenant_id: str | None = None,
        agent_id: str | None = None,
        category: OutcomeCategory | None = None,
        status: OutcomeStatus | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        limit: int = 100,
        offset: int = 0
    ) -> list[Outcome]:
        """查询结果

        Args:
            tenant_id: 按租户过滤
            agent_id: 按Agent过滤
            category: 按类别过滤
            status: 按状态过滤
            since: 起始时间
            until: 结束时间
            limit: 返回数量限制
            offset: 分页偏移

        Returns:
            匹配的结果列表
        """
        conditions = []
        params = []

        if tenant_id:
            conditions.append("tenant_id = ?")
            params.append(tenant_id)
        if agent_id:
            conditions.append("agent_id = ?")
            params.append(agent_id)
        if category:
            conditions.append("category = ?")
            params.append(category.value)
        if status:
            conditions.append("status = ?")
            params.append(status.value)
        if since:
            conditions.append("timestamp >= ?")
            params.append(since.isoformat())
        if until:
            conditions.append("timestamp <= ?")
            params.append(until.isoformat())

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                f"""SELECT * FROM outcomes
                   WHERE {where_clause}
                   ORDER BY timestamp DESC
                   LIMIT ? OFFSET ?""",
                params + [limit, offset]
            )

            rows = cursor.fetchall()
            return [self._row_to_outcome(row) for row in rows]

    def get_stats(
        self,
        tenant_id: str | None = None,
        since: datetime | None = None
    ) -> dict[str, Any]:
        """获取统计信息

        Returns:
            统计信息字典
        """
        conditions = ["1=1"]
        params = []

        if tenant_id:
            conditions.append("tenant_id = ?")
            params.append(tenant_id)
        if since:
            conditions.append("timestamp >= ?")
            params.append(since.isoformat())

        where_clause = " AND ".join(conditions)

        with sqlite3.connect(self.db_path) as conn:
            # 总数量
            total = conn.execute(
                f"SELECT COUNT(*) FROM outcomes WHERE {where_clause}",
                params
            ).fetchone()[0]

            # 状态分布
            status_dist = conn.execute(
                f"""SELECT status, COUNT(*) as count
                    FROM outcomes
                    WHERE {where_clause}
                    GROUP BY status""",
                params
            ).fetchall()

            # 平均执行时间
            avg_duration = conn.execute(
                f"SELECT AVG(duration_ms) FROM outcomes WHERE {where_clause}",
                params
            ).fetchone()[0] or 0

            # 成功率
            success_count = conn.execute(
                f"SELECT COUNT(*) FROM outcomes WHERE {where_clause} AND status = ?",
                params + [OutcomeStatus.SUCCESS.value]
            ).fetchone()[0]

            success_rate = success_count / total if total > 0 else 0

            return {
                "total_outcomes": total,
                "status_distribution": {row[0]: row[1] for row in status_dist},
                "avg_duration_ms": round(avg_duration, 2),
                "success_rate": round(success_rate, 4)
            }

    def add_user_feedback(
        self,
        outcome_id: str,
        feedback: str,
        score: int | None = None
    ) -> bool:
        """添加用户反馈

        Args:
            outcome_id: 结果ID
            feedback: 反馈文本
            score: 评分（1-5）
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "UPDATE outcomes SET user_feedback = ?, feedback_score = ? WHERE outcome_id = ?",
                    (feedback, score, outcome_id)
                )
                conn.commit()
            return True
        except (sqlite3.Error, TypeError) as e:
            print(f"Failed to add feedback: {e}")
            return False

    def _row_to_outcome(self, row: sqlite3.Row) -> Outcome:
        """数据库行转换为Outcome对象"""
        return Outcome(
            outcome_id=row["outcome_id"],
            category=OutcomeCategory(row["category"]),
            action=row["action"],
            agent_id=row["agent_id"],
            tenant_id=row["tenant_id"],
            status=OutcomeStatus(row["status"]),
            result=json.loads(row["result"]) if row["result"] else None,
            context=json.loads(row["context"]) if row["context"] else {},
            duration_ms=row["duration_ms"],
            resource_usage=json.loads(row["resource_usage"]) if row["resource_usage"] else {},
            user_feedback=row["user_feedback"],
            feedback_score=row["feedback_score"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            metadata=json.loads(row["metadata"]) if row["metadata"] else {}
        )


# ==================== 便捷函数 ====================

def record_task_outcome(
    collector: OutcomeCollector,
    task_id: str,
    agent_id: str,
    tenant_id: str,
    success: bool,
    result: object,
    duration_ms: int,
    context: dict | None = None
) -> bool:
    """便捷函数：记录任务执行结果"""
    import uuid

    outcome = Outcome(
        outcome_id=str(uuid.uuid4()),
        category=OutcomeCategory.TASK_EXECUTION,
        action=f"task:{task_id}",
        agent_id=agent_id,
        tenant_id=tenant_id,
        status=OutcomeStatus.SUCCESS if success else OutcomeStatus.FAILURE,
        result=result,
        context=context or {},
        duration_ms=duration_ms
    )

    return collector.record(outcome)
