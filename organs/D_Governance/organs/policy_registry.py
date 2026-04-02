"""---
Type: PolicyRegistry
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [policy, registry, governance, rules]
---"""
"""策略注册表模块 - 管理和查询治理策略"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class PolicyStatus(str, Enum):
    ACTIVE = "active"
    DRAFT = "draft"
    DEPRECATED = "deprecated"


@dataclass
class PolicyEvalResult:
    """策略评估结果"""
    policy_id: str
    passed: bool
    reason: Optional[str] = None
    details: Dict[str, Any] = None


@dataclass
class Policy:
    policy_id: str
    name: str
    description: str
    rules: Dict[str, Any]
    status: PolicyStatus
    version: str = "1.0"


class PolicyRegistry:
    """策略注册表"""
    
    def __init__(self):
        self._policies: Dict[str, Policy] = {}
    
    def register_policy(self, policy: Policy) -> bool:
        """注册策略"""
        self._policies[policy.policy_id] = policy
        return True
    
    def get_policy(self, policy_id: str) -> Optional[Policy]:
        """获取策略"""
        return self._policies.get(policy_id)
    
    def list_policies(
        self,
        status: Optional[PolicyStatus] = None
    ) -> List[Policy]:
        """列出策略"""
        policies = list(self._policies.values())
        if status:
            policies = [p for p in policies if p.status == status]
        return policies
    
    def deactivate_policy(self, policy_id: str) -> bool:
        """停用策略"""
        if policy_id in self._policies:
            self._policies[policy_id].status = PolicyStatus.DEPRECATED
            return True
        return False
