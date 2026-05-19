from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Economy/AGENTS.md
Layer: L3
---
"""


import json
import logging
import os
import sqlite3
import time
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Energy_Optimizer ≡ Efficiency_Enhancer
# 内涵 ≝ {Analyze, Suggest, Optimize}
# 外延 ≝ {e | e ∈ D-Economy ∧ optimizes(e, Energy)}
# 功能 ⊢ {AnalyzeConsumption, GenerateSuggestions, TrackSavings}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Economy
Constraint: "[!!] ENERGY_OPTIMIZATION_ANALYTICS"
Summary: '能量优化器 - 分析能量消耗并生成优化建议'
---

Energy Optimizer - 能量优化器

职责:
- 分析能量消耗模式
- 识别高能耗操作
- 生成优化建议
- 追踪节省的能量

作者: iFlow CLI
日期: 2026-03-03
状态: 生产就绪
"""


@dataclass
class EnergyRecord:
    """能量消耗记录"""

    timestamp: float
    operation: str
    energy_cost: float
    duration_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationSuggestion:
    """优化建议"""

    type: str  # 'cache', 'batch', 'async', 'compression'
    priority: str  # 'high', 'medium', 'low'
    message: str
    potential_saving_eu: float
    affected_operations: list[str]
    implementation_hint: str


class EnergyOptimizer(BaseMembrane):
    """能量优化器 - 分析能量消耗并生成优化建议"""

    def __init__(self, db_path: str | None = None) -> None:
        """
        初始化能量优化器

        Args:
            db_path: 数据库路径
        """
        super().__init__(metadata_path="D-Economy/organs/energy_optimizer.py")
        from nucleus.Z_Microkernel.facades import get_path_resolver

        resolver = get_path_resolver()
        self.db_path = db_path or os.environ.get(
            "BOS_ECONOMY_DB", resolver.resolve_db("economy", "economy.db")
        )
        self._records: list[EnergyRecord] = []
        self._suggestions: list[OptimizationSuggestion] = []
        self._total_saved_energy = 0.0
        self.initialize()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = ""  # Restore autocommit
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def initialize(self) -> None:
        """初始化数据库表"""
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS energy_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                operation TEXT NOT NULL,
                energy_cost REAL NOT NULL,
                duration_ms REAL NOT NULL,
                metadata TEXT
            );"""
            )

            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS optimization_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                priority TEXT NOT NULL,
                message TEXT NOT NULL,
                potential_saving_eu REAL NOT NULL,
                affected_operations TEXT NOT NULL,
                implementation_hint TEXT NOT NULL,
                created_at REAL NOT NULL,
                implemented INTEGER NOT NULL DEFAULT 0,
                implemented_at REAL
            );"""
            )

            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS energy_savings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                suggestion_id INTEGER NOT NULL,
                original_cost REAL NOT NULL,
                optimized_cost REAL NOT NULL,
                saved_energy REAL NOT NULL,
                saved_at REAL NOT NULL,
                FOREIGN KEY (suggestion_id) REFERENCES optimization_suggestions(id)
            );"""
            )

            conn.commit()

        _log.info("[*] EnergyOptimizer initialized")

    def record_energy_consumption(
        self,
        operation: str,
        energy_cost: float,
        duration_ms: float,
        metadata: dict[str, Any] = None,
    ) -> None:
        """
        记录能量消耗

        Args:
            operation: 操作名称
            energy_cost: 能量消耗（EU）
            duration_ms: 持续时间（毫秒）
            metadata: 元数据
        """
        record = EnergyRecord(
            timestamp=time.time(),
            operation=operation,
            energy_cost=energy_cost,
            duration_ms=duration_ms,
            metadata=metadata or {},
        )

        self._records.append(record)

        # 限制记录数量
        if len(self._records) > 10000:
            self._records = self._records[-5000:]

        # 保存到数据库
        with self._get_connection() as conn:
            conn.execute(
                """
            INSERT INTO energy_records
            (timestamp, operation, energy_cost, duration_ms, metadata)
            VALUES (?, ?, ?, ?, ?)
            """,
                (
                    record.timestamp,
                    record.operation,
                    record.energy_cost,
                    record.duration_ms,
                    json.dumps(record.metadata),
                ),
            )
            conn.commit()

    def analyze_consumption_patterns(self) -> dict[str, Any]:
        """
        分析能量消耗模式

        Returns:
            Dict: 消耗模式分析结果
        """
        if not self._records:
            return {"error": "No energy records available"}

        # 按操作分组
        operation_stats: dict[str, dict] = {}

        for record in self._records:
            if record.operation not in operation_stats:
                operation_stats[record.operation] = {
                    "count": 0,
                    "total_cost": 0.0,
                    "total_duration": 0.0,
                    "avg_cost": 0.0,
                    "avg_duration": 0.0,
                }

            stats = operation_stats[record.operation]
            stats["count"] += 1
            stats["total_cost"] += record.energy_cost
            stats["total_duration"] += record.duration_ms
            stats["avg_cost"] = stats["total_cost"] / stats["count"]
            stats["avg_duration"] = stats["total_duration"] / stats["count"]

        # 识别高能耗操作
        high_cost_ops = sorted(
            operation_stats.items(), key=lambda x: x[1]["total_cost"], reverse=True
        )[:10]

        # 识别频繁操作
        frequent_ops = sorted(operation_stats.items(), key=lambda x: x[1]["count"], reverse=True)[
            :10
        ]

        # 总体统计
        total_cost = sum(r.energy_cost for r in self._records)
        total_duration = sum(r.duration_ms for r in self._records)

        return {
            "total_records": len(self._records),
            "total_energy_cost": total_cost,
            "total_duration_ms": total_duration,
            "average_cost_per_operation": total_cost / len(self._records),
            "high_cost_operations": [{"operation": op, **stats} for op, stats in high_cost_ops],
            "frequent_operations": [{"operation": op, **stats} for op, stats in frequent_ops],
            "operation_count": len(operation_stats),
        }

    def generate_suggestions(self) -> list[OptimizationSuggestion]:
        """
        生成优化建议

        Returns:
            List[OptimizationSuggestion]: 优化建议列表
        """
        patterns = self.analyze_consumption_patterns()

        if "error" in patterns:
            return []

        suggestions = []

        # 建议 1: 高能耗操作应该使用缓存
        high_cost_ops = patterns["high_cost_operations"][:5]
        for op_stat in high_cost_ops:
            if op_stat["count"] >= 5 and op_stat["avg_cost"] > 5.0:
                potential_saving = op_stat["total_cost"] * 0.5  # 假设可节省50%
                suggestions.append(
                    OptimizationSuggestion(
                        type="cache",
                        priority="high",
                        message=f"操作 '{op_stat['operation']}' 执行 {op_stat['count']} 次，平均消耗 {op_stat['avg_cost']:.2f} EU，建议添加缓存",
                        potential_saving_eu=potential_saving,
                        affected_operations=[op_stat["operation"]],
                        implementation_hint=f"在 CognitiveGateway 中为 '{op_stat['operation']}' 添加智能缓存",
                    )
                )

        # 建议 2: 频繁操作应该批量处理
        frequent_ops = patterns["frequent_operations"][:5]
        for op_stat in frequent_ops:
            if op_stat["count"] >= 20 and op_stat["avg_cost"] < 2.0:
                potential_saving = op_stat["total_cost"] * 0.3  # 假设可节省30%
                suggestions.append(
                    OptimizationSuggestion(
                        type="batch",
                        priority="medium",
                        message=f"操作 '{op_stat['operation']}' 执行 {op_stat['count']} 次，建议批量处理以减少开销",
                        potential_saving_eu=potential_saving,
                        affected_operations=[op_stat["operation"]],
                        implementation_hint=f"将 '{op_stat['operation']}' 的多次调用合并为批量操作",
                    )
                )

        # 建议 3: 长时间操作应该异步化
        for op_stat in patterns["high_cost_operations"]:
            if op_stat["avg_duration"] > 1000:  # > 1秒
                potential_saving = op_stat["total_cost"] * 0.2  # 假设可节省20%
                suggestions.append(
                    OptimizationSuggestion(
                        type="async",
                        priority="medium",
                        message=f"操作 '{op_stat['operation']}' 平均耗时 {op_stat['avg_duration']:.0f}ms，建议异步执行",
                        potential_saving_eu=potential_saving,
                        affected_operations=[op_stat["operation"]],
                        implementation_hint=f"使用 asyncio 将 '{op_stat['operation']}' 改为异步执行",
                    )
                )

        # 建议 4: 大数据量操作应该压缩
        for op_stat in patterns["high_cost_operations"]:
            if "size" in str(op_stat.get("operation", "")) or "data" in str(
                op_stat.get("operation", "")
            ):
                potential_saving = op_stat["total_cost"] * 0.15  # 假设可节省15%
                suggestions.append(
                    OptimizationSuggestion(
                        type="compression",
                        priority="low",
                        message=f"操作 '{op_stat['operation']}' 可能涉及大数据量，建议使用压缩",
                        potential_saving_eu=potential_saving,
                        affected_operations=[op_stat["operation"]],
                        implementation_hint=f"对 '{op_stat['operation']}' 的数据使用 gzip 压缩",
                    )
                )

        # 保存建议到数据库
        self._save_suggestions(suggestions)

        self._suggestions = suggestions
        return suggestions

    def _save_suggestions(self, suggestions: list[OptimizationSuggestion]) -> None:
        """保存建议到数据库"""
        with self._get_connection() as conn:
            for suggestion in suggestions:
                conn.execute(
                    """
                INSERT INTO optimization_suggestions
                (type, priority, message, potential_saving_eu, affected_operations,
                 implementation_hint, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        suggestion.type,
                        suggestion.priority,
                        suggestion.message,
                        suggestion.potential_saving_eu,
                        json.dumps(suggestion.affected_operations),
                        suggestion.implementation_hint,
                        time.time(),
                    ),
                )
            conn.commit()

    def record_savings(
        self, suggestion_id: int, original_cost: float, optimized_cost: float
    ) -> float:
        """
        记录节省的能量

        Args:
            suggestion_id: 建议ID
            original_cost: 原始成本
            optimized_cost: 优化后成本

        Returns:
            saved_energy: 节省的能量
        """
        saved_energy = original_cost - optimized_cost
        self._total_saved_energy += saved_energy

        with self._get_connection() as conn:
            conn.execute(
                """
            INSERT INTO energy_savings
            (suggestion_id, original_cost, optimized_cost, saved_energy, saved_at)
            VALUES (?, ?, ?, ?, ?)
            """,
                (suggestion_id, original_cost, optimized_cost, saved_energy, time.time()),
            )

            # 标记建议为已实现
            conn.execute(
                """
            UPDATE optimization_suggestions
            SET implemented = 1, implemented_at = ?
            WHERE id = ?
            """,
                (time.time(), suggestion_id),
            )

            conn.commit()

        _log.info("💰 [Energy] Saved %s EU (suggestion #%s)", saved_energy, suggestion_id)
        return saved_energy

    def get_optimization_report(self) -> dict[str, Any]:
        """
        获取优化报告

        Returns:
            Dict: 优化报告
        """
        patterns = self.analyze_consumption_patterns()
        suggestions = self._suggestions or self.generate_suggestions()

        # 获取已实现的建议
        with self._get_connection() as conn:
            implemented_suggestions = conn.execute(
                """
            SELECT * FROM optimization_suggestions
            WHERE implemented = 1
            ORDER BY implemented_at DESC
            LIMIT 10
            """
            ).fetchall()

            total_savings = (
                conn.execute(
                    """
            SELECT SUM(saved_energy) as total
            FROM energy_savings
            """
                ).fetchone()["total"]
                or 0
            )

        # 按优先级分组建议
        suggestions_by_priority = {
            "high": [s for s in suggestions if s.priority == "high"],
            "medium": [s for s in suggestions if s.priority == "medium"],
            "low": [s for s in suggestions if s.priority == "low"],
        }

        total_potential_saving = sum(s.potential_saving_eu for s in suggestions)

        return {
            "consumption_patterns": patterns,
            "suggestions": [
                {
                    "type": s.type,
                    "priority": s.priority,
                    "message": s.message,
                    "potential_saving_eu": s.potential_saving_eu,
                    "affected_operations": s.affected_operations,
                    "implementation_hint": s.implementation_hint,
                }
                for s in suggestions
            ],
            "suggestions_by_priority": {
                priority: [
                    {
                        "type": s.type,
                        "message": s.message,
                        "potential_saving_eu": s.potential_saving_eu,
                    }
                    for s in priority_suggestions
                ]
                for priority, priority_suggestions in suggestions_by_priority.items()
            },
            "implemented_suggestions": [
                {
                    "id": s["id"],
                    "type": s["type"],
                    "message": s["message"],
                    "potential_saving_eu": s["potential_saving_eu"],
                    "implemented_at": s["implemented_at"],
                }
                for s in implemented_suggestions
            ],
            "total_potential_saving_eu": total_potential_saving,
            "total_actual_saving_eu": total_savings,
            "optimization_rate": (total_savings / total_potential_saving)
            if total_potential_saving > 0
            else 0,
        }

    def clear_old_records(self, days: int = 7) -> int:
        """
        清除旧记录

        Args:
            days: 保留天数

        Returns:
            deleted_count: 删除的记录数
        """
        cutoff_time = time.time() - (days * 24 * 3600)

        with self._get_connection() as conn:
            cursor = conn.execute(
                """
            DELETE FROM energy_records
            WHERE timestamp < ?
            """,
                (cutoff_time,),
            )
            deleted_count = cursor.rowcount
            conn.commit()

        _log.info("🗑️ [Energy] Cleared %s old records", deleted_count)
        return deleted_count

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return os.path.exists(self.db_path)


# 全局单例
EnergyOptimizerInstance = EnergyOptimizer()
