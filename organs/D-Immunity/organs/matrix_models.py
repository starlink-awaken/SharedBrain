import logging

from typing import Any

from pydantic import BaseModel, Field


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
Authority: D-Immunity/rules/system_integrity.md
Layer: L3
Constraint: "[!!] PYDANTIC_MATRIX_MODELS"
Summary: '利维坦矩阵模型 (重构版)：使用 Pydantic 实现具备强类型校验的系统节点与关系描述。'
---
"""
_log = logging.getLogger(__name__)
class Node(BaseModel):
    id: str


class Node(BaseModel):
    id: str
    layer: str
    type: str
    ideal_state: float = 1.0
    actual_state: float = 0.0
    performance_score: float | None = None


class RuleNode(Node):
    constraint: dict[str, Any] = Field(default_factory=dict)
    severity: str = "REQUIRED"


class ConceptNode(Node):
    definition: str = ""
    relations: list[str] = Field(default_factory=list)


class Edge(BaseModel):
    source: str
    target: str
    relation_type: str
    weight: float


class ComplianceEdge(Edge):
    violation_details: str | None = None


if __name__ == "__main__":
    # 事后反思：我是否完成了物理对齐？是的，定义了核心数据结构并升级为 Pydantic。
    test_node = Node(id="test", layer="L3", type="test_node")
    _log.info("✅ [Models] 测试节点实例化成功: {test_node.id}")
