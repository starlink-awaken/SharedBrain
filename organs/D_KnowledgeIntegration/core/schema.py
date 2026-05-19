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
# Schema ≡ Module
# 内涵 ≝ {Schema}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Schema)}
# 功能 ⊢ {Init_Schema, Execute_Schema, Validate_Schema}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
数据库Schema定义模块

定义D_KnowledgeIntegration所需的所有数据库表结构。
遵循KISS原则 - 简单的表结构，清晰的字段定义。
"""


import sqlite3
from pathlib import Path


class SchemaManager:
    """数据库Schema管理器 - 负责创建和管理所有表结构"""

    def __init__(self, db_path: str | Path) -> None:
        """
        初始化Schema管理器

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = Path(db_path)

    def init_schemas(self) -> None:
        """初始化所有schema"""
        conn = sqlite3.connect(self.db_path)
        try:
            # 1. 扩展FactGraph的元数据表
            self._create_knowledge_metadata_tables(conn)

            # 2. 模式存储表
            self._create_pattern_storage_tables(conn)

            # 3. 技能注册表
            self._create_skill_registry_tables(conn)

            # 4. 审计日志表
            self._create_audit_tables(conn)

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _create_knowledge_metadata_tables(self, conn: sqlite3.Connection) -> None:
        """创建知识元数据扩展表"""
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_metadata (
                knowledge_id TEXT PRIMARY KEY,
                -- D_Harvest相关
                harvest_source TEXT,
                harvest_quality REAL DEFAULT 0.0,
                harvest_timestamp TEXT,
                -- 时效性管理
                freshness_hours INTEGER DEFAULT 168,
                freshness_last_checked TEXT,
                is_stale BOOLEAN DEFAULT 0,
                -- 分类标签
                category TEXT,
                tags TEXT,
                -- 使用统计
                access_count INTEGER DEFAULT 0,
                last_accessed TEXT,
                -- 元数据
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)

        # 索引
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_knowledge_category ON knowledge_metadata(category)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_knowledge_freshness ON knowledge_metadata(is_stale)"
        )

    def _create_pattern_storage_tables(self, conn: sqlite3.Connection) -> None:
        """创建模式存储表"""
        # 模式主表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evolution_patterns (
                pattern_id TEXT PRIMARY KEY,
                pattern_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                frequency INTEGER DEFAULT 1,
                source_domain TEXT,
                extracted_at TEXT NOT NULL,
                validated BOOLEAN DEFAULT 0,
                validation_score REAL,

                -- 模式数据 (JSON格式)
                facts_json TEXT NOT NULL,
                metadata_json TEXT,

                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)

        # 模式-事实关联表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pattern_facts (
                pattern_id TEXT NOT NULL,
                fact_triple_id TEXT NOT NULL,
                position INTEGER NOT NULL,

                PRIMARY KEY (pattern_id, fact_triple_id, position),
                FOREIGN KEY (pattern_id) REFERENCES evolution_patterns(pattern_id) ON DELETE CASCADE
            )
        """)

        # 索引
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_pattern_type ON evolution_patterns(pattern_type)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_pattern_confidence ON evolution_patterns(confidence)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_pattern_domain ON evolution_patterns(source_domain)"
        )

    def _create_skill_registry_tables(self, conn: sqlite3.Connection) -> None:
        """创建技能注册表"""
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skill_registry (
                skill_id TEXT PRIMARY KEY,
                skill_name TEXT NOT NULL UNIQUE,
                skill_type TEXT NOT NULL,

                -- 来源信息
                source_pattern_id TEXT,
                source_type TEXT,

                -- 技能定义
                definition_json TEXT NOT NULL,
                implementation_json TEXT,

                -- 质量评估
                quality_score REAL DEFAULT 0.0,
                roi_score REAL DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0,

                -- 状态
                status TEXT DEFAULT 'draft',

                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)

        # 技能依赖关系表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skill_dependencies (
                skill_id TEXT NOT NULL,
                depends_on_skill_id TEXT NOT NULL,

                PRIMARY KEY (skill_id, depends_on_skill_id),
                FOREIGN KEY (skill_id) REFERENCES skill_registry(skill_id) ON DELETE CASCADE,
                FOREIGN KEY (depends_on_skill_id) REFERENCES skill_registry(skill_id) ON DELETE CASCADE
            )
        """)

        # 索引
        conn.execute("CREATE INDEX IF NOT EXISTS idx_skill_type ON skill_registry(skill_type)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_skill_status ON skill_registry(status)")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_skill_quality ON skill_registry(quality_score)"
        )

    def _create_audit_tables(self, conn: sqlite3.Connection) -> None:
        """创建审计日志表"""
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                log_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                component TEXT NOT NULL,

                -- 事件数据
                event_data_json TEXT NOT NULL,
                result_json TEXT,

                -- 元数据
                user_id TEXT,
                session_id TEXT,
                timestamp TEXT DEFAULT (datetime('now')),

                -- 关联
                correlation_id TEXT,
                parent_event_id TEXT
            )
        """)

        # 索引
        conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_type ON audit_log(event_type)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_component ON audit_log(component)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp)")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_audit_correlation ON audit_log(correlation_id)"
        )


def get_schema_manager(db_path: str | Path) -> SchemaManager:
    """
    获取Schema管理器实例

    Args:
        db_path: 数据库路径

    Returns:
        SchemaManager实例
    """
    return SchemaManager(db_path)
