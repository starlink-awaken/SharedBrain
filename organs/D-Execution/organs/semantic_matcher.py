from dataclasses import dataclass

from organs.semantic_index import SemanticIndex
import logging


"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/semantic_matcher.py'
Tags:
- auto-metadata
---
"""

_log = logging.getLogger(__name__)

@dataclass
class RoleMatchResult:



@dataclass
class RoleMatchResult:
    role_id: str
    match_mode: str
    total_score: float
    confidence: float
    matched_materials: list
    is_fallback: bool = False


class SemanticMatcher:
    def __init__(self):
        self.semantic_needs = {}
        self.semantic_index = SemanticIndex()
        self.fallback_map = {"needs.arch.audit": "axiom-weaver", "needs.sec.audit": "omega-auditor"}
        _log.info("SemanticMatcher initialized")

    def match_role_for_need(self, need_id, threshold=0.85):
        _log.info("Matching need: {need_id}")

        # 这里是简化逻辑，实际应该查询索引
        if "audit" in need_id:
            return RoleMatchResult("axiom-weaver", "dynamic", 0.95, 0.96, [], False)

        # Fallback
        rid = self.fallback_map.get(need_id, "sisyphus")
        return RoleMatchResult(rid, "fallback", 1.0, 1.0, [], True)
