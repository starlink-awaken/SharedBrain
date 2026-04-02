"""---
Type: ApprovalRouter
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [approval, routing, governance]
---"""
"""审批路由模块 - 将审批请求路由至正确的决策者"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"
    CANCELLED = "cancelled"
    ROUTED = "routed"


# 导出常量供测试使用
STATUS_PENDING = ApprovalStatus.PENDING
STATUS_APPROVED = ApprovalStatus.APPROVED
STATUS_REJECTED = ApprovalStatus.REJECTED
STATUS_ESCALATED = ApprovalStatus.ESCALATED
STATUS_CANCELLED = ApprovalStatus.CANCELLED
STATUS_ROUTED = ApprovalStatus.ROUTED


@dataclass
class ApprovalRequest:
    request_id: str
    requester_id: str
    action: str
    resource: str
    context: Dict[str, Any]
    status: ApprovalStatus = ApprovalStatus.PENDING


@dataclass
class ApprovalDecision:
    request_id: str
    approver_id: str
    decision: str
    reason: Optional[str] = None


class ApprovalRouter:
    """审批路由器"""
    
    def __init__(self):
        self._routes: Dict[str, str] = {}
        self._pending: Dict[str, ApprovalRequest] = {}
    
    def register_route(self, action_pattern: str, approver_id: str) -> None:
        """注册审批路由规则"""
        self._routes[action_pattern] = approver_id
    
    def route_request(self, request: ApprovalRequest) -> Optional[str]:
        """将审批请求路由至决策者"""
        for pattern, approver in self._routes.items():
            if pattern in request.action:
                self._pending[request.request_id] = request
                return approver
        return None
    
    def get_pending(self, approver_id: str) -> List[ApprovalRequest]:
        """获取指定审批者的待处理请求"""
        return [r for r in self._pending.values() if r.status == ApprovalStatus.PENDING]
    
    def make_decision(self, decision: ApprovalDecision) -> bool:
        """处理审批决策"""
        if decision.request_id in self._pending:
            request = self._pending[decision.request_id]
            request.status = ApprovalStatus(decision.decision)
            return True
        return False
