"""---
Type: ReviewPipeline
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [review, pipeline, governance, audit]
---"""
"""审查流水线模块 - 管理代码和配置审查流程"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class ReviewStatus(str, Enum):
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CHANGES_REQUESTED = "changes_requested"


class ReviewStage:
    """审查阶段"""
    
    def __init__(self, name: str, reviewers: List[str]):
        self.name = name
        self.reviewers = reviewers
        self.status = ReviewStatus.PENDING


@dataclass
class ReviewItem:
    item_id: str
    item_type: str  # code, config, doc
    content_hash: str
    submitter: str
    status: ReviewStatus
    reviewers: List[str]
    created_at: datetime
    metadata: Dict[str, Any]


class ReviewPipeline:
    """审查流水线"""
    
    def __init__(self):
        self._items: Dict[str, ReviewItem] = {}
    
    def submit_item(self, item: ReviewItem) -> bool:
        """提交审查项"""
        self._items[item.item_id] = item
        return True
    
    def assign_reviewers(self, item_id: str, reviewers: List[str]) -> bool:
        """分配审查者"""
        if item_id in self._items:
            self._items[item_id].reviewers = reviewers
            self._items[item_id].status = ReviewStatus.IN_REVIEW
            return True
        return False
    
    def update_status(
        self,
        item_id: str,
        status: ReviewStatus,
        reviewer: str
    ) -> bool:
        """更新审查状态"""
        if item_id in self._items and reviewer in self._items[item_id].reviewers:
            self._items[item_id].status = status
            return True
        return False
    
    def get_pending_reviews(self, reviewer: Optional[str] = None) -> List[ReviewItem]:
        """获取待审查项"""
        items = [i for i in self._items.values() 
                 if i.status in (ReviewStatus.PENDING, ReviewStatus.IN_REVIEW)]
        if reviewer:
            items = [i for i in items if reviewer in i.reviewers]
        return items
