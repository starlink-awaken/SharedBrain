# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
Alembic迁移脚本 - D_KnowledgeIntegration数据库迁移

使用alembic创建和管理数据库版本迁移。
"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """初始化数据库schema - 创建所有表"""

    # 1. 知识元数据扩展表
    op.create_table(
        "knowledge_metadata",
        sa.Column("knowledge_id", sa.String(), nullable=False),
        sa.Column("harvest_source", sa.String(), nullable=True),
        sa.Column("harvest_quality", sa.Float(), nullable=True),
        sa.Column("harvest_timestamp", sa.String(), nullable=True),
        sa.Column("freshness_hours", sa.Integer(), nullable=True),
        sa.Column("freshness_last_checked", sa.String(), nullable=True),
        sa.Column("is_stale", sa.Boolean(), nullable=True),
        sa.Column("category", sa.String(), nullable=True),
        sa.Column("tags", sa.String(), nullable=True),
        sa.Column("access_count", sa.Integer(), nullable=True),
        sa.Column("last_accessed", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=True),
        sa.Column("updated_at", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("knowledge_id"),
    )
    op.create_index("idx_knowledge_category", "knowledge_metadata", ["category"])
    op.create_index("idx_knowledge_freshness", "knowledge_metadata", ["is_stale"])

    # 2. 进化模式存储表
    op.create_table(
        "evolution_patterns",
        sa.Column("pattern_id", sa.String(), nullable=False),
        sa.Column("pattern_type", sa.String(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("frequency", sa.Integer(), nullable=True),
        sa.Column("source_domain", sa.String(), nullable=True),
        sa.Column("extracted_at", sa.String(), nullable=False),
        sa.Column("validated", sa.Boolean(), nullable=True),
        sa.Column("validation_score", sa.Float(), nullable=True),
        sa.Column("facts_json", sa.String(), nullable=False),
        sa.Column("metadata_json", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=True),
        sa.Column("updated_at", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("pattern_id"),
    )
    op.create_index("idx_pattern_type", "evolution_patterns", ["pattern_type"])
    op.create_index("idx_pattern_confidence", "evolution_patterns", ["confidence"])
    op.create_index("idx_pattern_domain", "evolution_patterns", ["source_domain"])

    # 3. 模式-事实关联表
    op.create_table(
        "pattern_facts",
        sa.Column("pattern_id", sa.String(), nullable=False),
        sa.Column("fact_triple_id", sa.String(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("pattern_id", "fact_triple_id", "position"),
    )

    # 4. 技能注册表
    op.create_table(
        "skill_registry",
        sa.Column("skill_id", sa.String(), nullable=False),
        sa.Column("skill_name", sa.String(), nullable=False),
        sa.Column("skill_type", sa.String(), nullable=False),
        sa.Column("source_pattern_id", sa.String(), nullable=True),
        sa.Column("source_type", sa.String(), nullable=True),
        sa.Column("definition_json", sa.String(), nullable=False),
        sa.Column("implementation_json", sa.String(), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("roi_score", sa.Float(), nullable=True),
        sa.Column("usage_count", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(), nullable=True),
        sa.Column("created_at", sa.String(), nullable=True),
        sa.Column("updated_at", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("skill_id"),
        sa.UniqueConstraint("skill_name"),
    )
    op.create_index("idx_skill_type", "skill_registry", ["skill_type"])
    op.create_index("idx_skill_status", "skill_registry", ["status"])
    op.create_index("idx_skill_quality", "skill_registry", ["quality_score"])

    # 5. 技能依赖关系表
    op.create_table(
        "skill_dependencies",
        sa.Column("skill_id", sa.String(), nullable=False),
        sa.Column("depends_on_skill_id", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("skill_id", "depends_on_skill_id"),
    )

    # 6. 审计日志表
    op.create_table(
        "audit_log",
        sa.Column("log_id", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("component", sa.String(), nullable=False),
        sa.Column("event_data_json", sa.String(), nullable=False),
        sa.Column("result_json", sa.String(), nullable=True),
        sa.Column("user_id", sa.String(), nullable=True),
        sa.Column("session_id", sa.String(), nullable=True),
        sa.Column("timestamp", sa.String(), nullable=True),
        sa.Column("correlation_id", sa.String(), nullable=True),
        sa.Column("parent_event_id", sa.String(), nullable=True),
    )
    op.create_index("idx_audit_type", "audit_log", ["event_type"])
    op.create_index("idx_audit_component", "audit_log", ["component"])
    op.create_index("idx_audit_timestamp", "audit_log", ["timestamp"])
    op.create_index("idx_audit_correlation", "audit_log", ["correlation_id"])


def downgrade() -> None:
    """回滚到初始状态"""
    op.drop_table("audit_log")
    op.drop_table("skill_dependencies")
    op.drop_table("skill_registry")
    op.drop_table("pattern_facts")
    op.drop_table("evolution_patterns")
    op.drop_table("knowledge_metadata")
