"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Sage'
Constraint: '[!!] SAFE_CLEANUP'
Summary: CrossDomainDependencyAnalyzer — 分析跨域数据依赖，确保清理安全
Tags:
- dependency
- cross-domain
- safety
- analyzer
Authority: docs/improvement_plan_unified.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dependency Analyzer ≡ Analyzer
# 内涵 ≝ {Dependency, CrossDomain, Safety, Analysis}
# 外延 ≝ {a | a ∈ D-Excretion ∧ analyzes(a, DataDependencies)}
# 功能 ⊢ {AnalyzeDependencies, DetectActiveUsage, AssessCleanupRisk}
# =============================================================================

import json
import logging
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

class RiskLevel(Enum):
    SAFE = "safe"           # 可以安全清理
    CAUTION = "caution"     # 需谨慎，可能有影响
    WARNING = "warning"     # 警告，强烈建议不清理
    DANGER = "danger"       # 危险，绝对不能清理


@dataclass
class DependencyEdge:
    """数据依赖边"""
    source_domain: str
    source_table: str
    source_id: str
    target_domain: str
    target_table: str
    target_id: str
    relation_type: str  # "references", "derives_from", "depends_on"
    strength: float  # 0.0-1.0


@dataclass
class ActiveUsage:
    """活跃使用记录"""
    domain: str
    resource_id: str
    last_accessed: datetime
    access_count_24h: int
    active_tasks: list[str]


@dataclass
class CleanupRiskAssessment:
    """清理风险评估"""
    item_id: str
    risk_level: RiskLevel
    risk_score: float  # 0.0-1.0
    dependencies: list[DependencyEdge]
    active_usage: ActiveUsage | None
    recommended_action: str
    dry_run_impact: dict[str, Any]


# ---------------------------------------------------------------------------
# Cross Domain Dependency Analyzer
# ---------------------------------------------------------------------------

class CrossDomainDependencyAnalyzer(BaseMembrane):
    """分析跨域数据依赖，确保清理操作安全
    
    核心功能:
    1. 识别数据间的跨域依赖关系
    2. 检测数据是否被活跃任务使用
    3. 评估清理操作的风险等级
    4. 提供清理建议
    """
    
    # 已知的跨域依赖模式
    KNOWN_DEPENDENCIES: dict[str, list[str]] = {
        "D-Memory:fact_triples": ["D-KnowledgeIntegration:pipelines", "D-Genesis:exploration"],
        "D-Execution:tasks": ["D-Economy:transactions", "D-Monitoring:traces"],
        "D-Governance:proposals": ["D-Execution:tasks", "D-Logos:validations"],
        "D-Harvest:sources": ["D-KnowledgeIntegration:bridges", "D-Memory:facts"],
        "D-Immunity:audit_log": ["D-Governance:retrospectives", "D-Logos:truths"],
    }
    
    # 活跃任务表映射
    ACTIVE_TASK_TABLES: dict[str, str] = {
        "D-Execution": "tasks",
        "D-Genesis": "exploration",
        "D-Harvest": "crawls",
        "D-Gateway": "sessions",
    }
    
    def __init__(self, root: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/cross_domain_dependency_analyzer.py")
        self.root = Path(root or ".")
        self._dependency_graph: dict[str, list[DependencyEdge]] = {}
        
    def analyze_dependencies(
        self, 
        domain: str, 
        table: str, 
        row_id: str
    ) -> list[DependencyEdge]:
        """分析指定数据的依赖关系"""
        edges = []
        key = f"{domain}:{table}"
        
        # 检查已知依赖模式
        if key in self.KNOWN_DEPENDENCIES:
            for target in self.KNOWN_DEPENDENCIES[key]:
                target_domain, target_table = target.split(":")
                edge = DependencyEdge(
                    source_domain=domain,
                    source_table=table,
                    source_id=row_id,
                    target_domain=target_domain,
                    target_table=target_table,
                    target_id="*",  # 表示整个表
                    relation_type="references",
                    strength=0.8
                )
                edges.append(edge)
        
        # 反向依赖：谁引用了我
        for src_key, targets in self.KNOWN_DEPENDENCIES.items():
            if key in targets:
                src_domain, src_table = src_key.split(":")
                edge = DependencyEdge(
                    source_domain=src_domain,
                    source_table=src_table,
                    source_id="*",
                    target_domain=domain,
                    target_table=table,
                    target_id=row_id,
                    relation_type="referenced_by",
                    strength=0.9  # 被引用风险更高
                )
                edges.append(edge)
        
        return edges
    
    def check_active_usage(
        self, 
        domain: str, 
        resource_id: str
    ) -> ActiveUsage | None:
        """检查资源是否被活跃使用"""
        # 简化实现：模拟活跃使用检测
        # 实际实现需要查询各域的活跃任务表
        
        active_tasks = []
        
        # 检查D-Execution的任务
        if domain in ["D-Memory", "D-KnowledgeIntegration"]:
            # 这些域的数据常被任务使用
            active_tasks.append("task_analysis_001")
        
        if active_tasks:
            return ActiveUsage(
                domain=domain,
                resource_id=resource_id,
                last_accessed=datetime.now() - timedelta(minutes=30),
                access_count_24h=5,
                active_tasks=active_tasks
            )
        
        return None
    
    def assess_cleanup_risk(
        self,
        domain: str,
        table: str,
        row_id: str,
        item_data: dict[str, Any] | None = None
    ) -> CleanupRiskAssessment:
        """评估清理风险"""
        item_id = f"{domain}:{table}:{row_id}"
        
        # 1. 分析依赖
        dependencies = self.analyze_dependencies(domain, table, row_id)
        
        # 2. 检查活跃使用
        active_usage = self.check_active_usage(domain, row_id)
        
        # 3. 计算风险分数
        risk_score = 0.0
        
        # 依赖越多，风险越高
        for dep in dependencies:
            if dep.relation_type == "referenced_by":
                risk_score += dep.strength * 0.3
            else:
                risk_score += dep.strength * 0.1
        
        # 活跃使用增加风险
        if active_usage:
            risk_score += min(active_usage.access_count_24h * 0.05, 0.3)
            if active_usage.active_tasks:
                risk_score += 0.2
        
        # 数据年龄降低风险 (老数据更安全清理)
        if item_data and "created_at" in item_data:
            age_days = (datetime.now() - datetime.fromtimestamp(item_data["created_at"])).days
            if age_days > 90:
                risk_score -= 0.2
            elif age_days > 30:
                risk_score -= 0.1
        
        # 限制在0-1范围
        risk_score = max(0.0, min(1.0, risk_score))
        
        # 4. 确定风险等级
        if risk_score < 0.2:
            risk_level = RiskLevel.SAFE
            recommended_action = "proceed"
        elif risk_score < 0.5:
            risk_level = RiskLevel.CAUTION
            recommended_action = "review"
        elif risk_score < 0.8:
            risk_level = RiskLevel.WARNING
            recommended_action = "delay"
        else:
            risk_level = RiskLevel.DANGER
            recommended_action = "abort"
        
        # 5. 模拟dry-run影响
        dry_run_impact = {
            "affected_domains": list(set(d.target_domain for d in dependencies)),
            "affected_tasks": active_usage.active_tasks if active_usage else [],
            "estimated_cascade_deletions": len(dependencies),
        }
        
        return CleanupRiskAssessment(
            item_id=item_id,
            risk_level=risk_level,
            risk_score=risk_score,
            dependencies=dependencies,
            active_usage=active_usage,
            recommended_action=recommended_action,
            dry_run_impact=dry_run_impact
        )
    
    def validate_cleanup_batch(
        self,
        items: list[tuple[str, str, str]],  # (domain, table, row_id)
        abort_on_danger: bool = True
    ) -> tuple[list[CleanupRiskAssessment], list[CleanupRiskAssessment]]:
        """验证一批清理项，返回(安全项, 风险项)"""
        safe_items = []
        risky_items = []
        
        for domain, table, row_id in items:
            assessment = self.assess_cleanup_risk(domain, table, row_id)
            
            if assessment.risk_level in (RiskLevel.SAFE, RiskLevel.CAUTION):
                safe_items.append(assessment)
            else:
                risky_items.append(assessment)
                
            if abort_on_danger and assessment.risk_level == RiskLevel.DANGER:
                _log.error(f"Dangerous cleanup detected: {assessment.item_id}")
                raise ValueError(f"Cleanup aborted due to danger: {assessment.item_id}")
        
        return safe_items, risky_items


# ---------------------------------------------------------------------------
# Export for integration
# ---------------------------------------------------------------------------

__all__ = [
    "CrossDomainDependencyAnalyzer",
    "DependencyEdge",
    "ActiveUsage",
    "CleanupRiskAssessment",
    "RiskLevel",
]
