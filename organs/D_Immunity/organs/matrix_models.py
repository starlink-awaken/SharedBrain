from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
from typing import Any

from pydantic import BaseModel, Field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Model
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
Constraint: "[!!] PYDANTIC_MATRIX_MODELS"
Summary: '利维坦矩阵模型 (重构版)：使用 Pydantic 实现具备强类型校验的系统节点与关系描述。'
---
"""
_log = logging.getLogger(__name__)


class Node(BaseModel):
    id: str
    layer: str
    type: str
    ideal_state: float = 1.0
    actual_state: float = 0.0
    performance_score: float | None = None


class RuleNode(Node, BaseMembrane):
    constraint: dict[str, Any] = Field(default_factory=dict)
    severity: str = "REQUIRED"


class ConceptNode(Node, BaseMembrane):
    definition: str = ""
    relations: list[str] = Field(default_factory=list)


class Edge(BaseModel):
    source: str
    target: str
    relation_type: str
    weight: float


class ComplianceEdge(Edge, BaseMembrane):
    violation_details: str | None = None


# Architecture threat definitions for governance integration
# Maps violation types to threat levels (TL1-TL5)
ARCHITECTURE_THREATS = {
    "NUCLEUS_CONTAMINATION": {
        "threat_level": 5,
        "category": "nucleus_purity",
        "description": "Organ directory found in nucleus (violates R0-ACT-SYS-AX01)",
        "severity": "CRITICAL",
    },
    "CORE_INTERFACE_VIOLATION": {
        "threat_level": 5,
        "category": "microkernel_structure",
        "description": "Non-core directory in Z-Microkernel (violates R0-ACT-SYS-AX02)",
        "severity": "CRITICAL",
    },
    "BREAKING_CHANGE_NO_MIGRATION": {
        "threat_level": 4,
        "category": "backward_compatibility",
        "description": "Breaking change without migration path",
        "severity": "HIGH",
    },
    "MISSING_BACKWARD_COMPAT": {
        "threat_level": 4,
        "category": "backward_compatibility",
        "description": "Missing backward compatibility redirect",
        "severity": "HIGH",
    },
    "TEST_COLOCATION": {
        "threat_level": 3,
        "category": "test_centralization",
        "description": "Test file co-located with module code",
        "severity": "MEDIUM",
    },
    "NAMING_VIOLATION": {
        "threat_level": 3,
        "category": "naming_conventions",
        "description": "File or directory naming convention violation",
        "severity": "MEDIUM",
    },
    "DOC_MISPLACEMENT": {
        "threat_level": 2,
        "category": "documentation_organization",
        "description": "Documentation file in wrong location",
        "severity": "LOW",
    },
    "SUBOPTIMAL_ORGANIZATION": {
        "threat_level": 2,
        "category": "organization",
        "description": "Suboptimal file or directory organization",
        "severity": "LOW",
    },
    "STYLE_INCONSISTENCY": {
        "threat_level": 1,
        "category": "style",
        "description": "Code style inconsistency",
        "severity": "INFO",
    },
}


def get_architecture_threat_level(violation_type: str) -> int:
    """Get threat level for an architecture violation type.

    Args:
        violation_type: Type of architecture violation

    Returns:
        Threat level (1-5), defaults to 1 if unknown
    """
    threat = ARCHITECTURE_THREATS.get(violation_type, {})
    return threat.get("threat_level", 1)


def get_architecture_threat_category(violation_type: str) -> str:
    """Get category for an architecture violation type.

    Args:
        violation_type: Type of architecture violation

    Returns:
        Category string, defaults to "unknown" if not found
    """
    threat = ARCHITECTURE_THREATS.get(violation_type, {})
    return threat.get("category", "unknown")


if __name__ == "__main__":
    # 事后反思：我是否完成了物理对齐？是的，定义了核心数据结构并升级为 Pydantic。
    test_node = Node(id="test", layer="L3", type="test_node")
    _log.info("✅ [Models] 测试节点实例化成功: {test_node.id}")
