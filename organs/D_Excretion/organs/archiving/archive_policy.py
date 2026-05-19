from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: ArchivePolicy — lifecycle rule engine with automatic archive triggering
Tags:
- archive
- policy
- lifecycle
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Archive Policy ≡ Engine
# 内涵 ≝ {Archive, Policy, Engine}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, ArchivePolicy)}
# 功能 ⊢ {Archive_Policy, Init_Policy, Validate_Engine}
# =============================================================================
import enum
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = ProjectPaths.get_db_path("excretion", "archive_policies.db")


class ArchiveTrigger(enum.Enum):
    """枚举可用的归档触发机制。"""

    TTL_EXPIRED = "ttl_expired"
    SIZE_THRESHOLD = "size_threshold"
    ACCESS_FREQUENCY = "access_frequency"
    MANUAL = "manual"


@dataclass
class PolicyRule:
    """定义单个归档策略规则。"""

    name: str
    trigger: ArchiveTrigger
    ttl_seconds: float | None = None
    max_size_bytes: int | None = None
    min_access_count: int | None = None
    target_domain: str = "*"
    priority: int = 0
    enabled: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)

    def matches(self, item: dict[str, Any]) -> bool:
        """评估项目是否匹配此策略规则。"""
        if not self.enabled:
            return False

        # 域名匹配
        if self.target_domain != "*" and item.get("domain") != self.target_domain:
            return False

        # TTL过期检查
        if self.trigger == ArchiveTrigger.TTL_EXPIRED and self.ttl_seconds:
            created_at = item.get("created_at", 0)
            return (time.time() - created_at) >= self.ttl_seconds

        # 大小阈值检查
        if self.trigger == ArchiveTrigger.SIZE_THRESHOLD and self.max_size_bytes:
            return item.get("size_bytes", 0) >= self.max_size_bytes

        # 访问频率检查
        if self.trigger == ArchiveTrigger.ACCESS_FREQUENCY and self.min_access_count:
            return item.get("access_count", 0) >= self.min_access_count

        return False

    def to_dict(self) -> dict[str, Any]:
        """将规则序列化为字典。"""
        return {
            "name": self.name,
            "trigger": self.trigger.value,
            "ttl_seconds": self.ttl_seconds,
            "max_size_bytes": self.max_size_bytes,
            "min_access_count": self.min_access_count,
            "target_domain": self.target_domain,
            "priority": self.priority,
            "enabled": self.enabled,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PolicyRule:
        """从字典反序列化规则。"""
        trigger = ArchiveTrigger(data["trigger"])
        return cls(
            name=data["name"],
            trigger=trigger,
            ttl_seconds=data.get("ttl_seconds"),
            max_size_bytes=data.get("max_size_bytes"),
            min_access_count=data.get("min_access_count"),
            target_domain=data.get("target_domain", "*"),
            priority=data.get("priority", 0),
            enabled=data.get("enabled", True),
            metadata=data.get("metadata", {}),
        )


class ArchivePolicy(BaseMembrane):
    """归档策略引擎 - 管理和评估生命周期规则。

    提供策略规则的持久化存储、自动归档触发、策略评估和
    优先级排序功能。
    """

    def __init__(self, db_path: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/archive_policy.py")
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS policy_rules (
                    name          TEXT PRIMARY KEY,
                    trigger       TEXT NOT NULL,
                    ttl_seconds   REAL,
                    max_size_bytes INTEGER,
                    min_access_count INTEGER,
                    target_domain TEXT DEFAULT '*',
                    priority      INTEGER DEFAULT 0,
                    enabled       INTEGER DEFAULT 1,
                    metadata      TEXT DEFAULT '{}',
                    created_at    REAL NOT NULL,
                    updated_at    REAL NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_target_domain ON policy_rules(target_domain)"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_priority ON policy_rules(priority DESC)")
            conn.commit()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_rule(self, rule: PolicyRule) -> None:
        """添加新的策略规则到数据库。"""
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO policy_rules
                    (name, trigger, ttl_seconds, max_size_bytes, min_access_count,
                     target_domain, priority, enabled, metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rule.name,
                    rule.trigger.value,
                    rule.ttl_seconds,
                    rule.max_size_bytes,
                    rule.min_access_count,
                    rule.target_domain,
                    rule.priority,
                    1 if rule.enabled else 0,
                    rule.metadata,
                    now,
                    now,
                ),
            )
            conn.commit()
        _log.info("Added archive policy rule: %s", rule.name)

    def remove_rule(self, rule_name: str) -> bool:
        """从数据库删除策略规则。"""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM policy_rules WHERE name = ?", (rule_name,))
            conn.commit()
        removed = cursor.rowcount > 0
        if removed:
            _log.info("Removed archive policy rule: %s", rule_name)
        return removed

    def get_rule(self, rule_name: str) -> PolicyRule | None:
        """获取指定名称的策略规则。"""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM policy_rules WHERE name = ?", (rule_name,)).fetchone()
        if row is None:
            return None
        return PolicyRule(
            name=row["name"],
            trigger=ArchiveTrigger(row["trigger"]),
            ttl_seconds=row["ttl_seconds"],
            max_size_bytes=row["max_size_bytes"],
            min_access_count=row["min_access_count"],
            target_domain=row["target_domain"],
            priority=row["priority"],
            enabled=bool(row["enabled"]),
            metadata=row["metadata"],
        )

    def list_rules(self, domain: str | None = None, enabled_only: bool = False) -> list[PolicyRule]:
        """列出策略规则，可选按域和启用状态过滤。"""
        query = "SELECT * FROM policy_rules"
        params: list = []

        conditions = []
        if domain:
            conditions.append("target_domain = ? OR target_domain = '*'")
            params.append(domain)
        if enabled_only:
            conditions.append("enabled = 1")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY priority DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            PolicyRule(
                name=row["name"],
                trigger=ArchiveTrigger(row["trigger"]),
                ttl_seconds=row["ttl_seconds"],
                max_size_bytes=row["max_size_bytes"],
                min_access_count=row["min_access_count"],
                target_domain=row["target_domain"],
                priority=row["priority"],
                enabled=bool(row["enabled"]),
                metadata=row["metadata"],
            )
            for row in rows
        ]

    def evaluate(self, item: dict[str, Any]) -> list[PolicyRule]:
        """评估项目是否应触发归档，返回匹配的规则列表。"""
        rules = self.list_rules(domain=item.get("domain"), enabled_only=True)
        matching = [rule for rule in rules if rule.matches(item)]
        return sorted(matching, key=lambda r: r.priority, reverse=True)

    def trigger_archive(self, item: dict[str, Any]) -> dict[str, Any]:
        """评估项目并执行归档触发逻辑。"""
        matching_rules = self.evaluate(item)
        return {
            "should_archive": len(matching_rules) > 0,
            "matching_rules": [r.name for r in matching_rules],
            "highest_priority": matching_rules[0].priority if matching_rules else None,
            "trigger_type": matching_rules[0].trigger.value if matching_rules else None,
        }

    def update_rule(self, rule_name: str, **kwargs: object) -> bool:
        """更新现有策略规则的字段。"""
        allowed_fields = {
            "trigger",
            "ttl_seconds",
            "max_size_bytes",
            "min_access_count",
            "target_domain",
            "priority",
            "enabled",
            "metadata",
        }
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not updates:
            return False

        set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
        values = list(updates.values())
        values.append(rule_name)

        with self._connect() as conn:
            cursor = conn.execute(
                f"UPDATE policy_rules SET {set_clause}, updated_at = ? WHERE name = ?",
                values + [time.time()],
            )
            conn.commit()
        updated = cursor.rowcount > 0
        if updated:
            _log.info("Updated archive policy rule: %s", rule_name)
        return updated

    def get_statistics(self) -> dict[str, Any]:
        """获取策略引擎的统计信息。"""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM policy_rules").fetchone()[0]
            enabled = conn.execute(
                "SELECT COUNT(*) FROM policy_rules WHERE enabled = 1"
            ).fetchone()[0]

            by_trigger = conn.execute(
                "SELECT trigger, COUNT(*) FROM policy_rules GROUP BY trigger"
            ).fetchall()

        return {
            "total_rules": total,
            "enabled_rules": enabled,
            "by_trigger": {row[0]: row[1] for row in by_trigger},
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态的完整性。"""
        return self.db_path.exists()
