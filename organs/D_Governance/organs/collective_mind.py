"""---
Type: CollectiveMind
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [collective, mind, governance, deliberation]
---"""
"""集体心智模块 - 分布式审议和共识达成"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class DeliberationStatus(str, Enum):
    ACTIVE = "active"
    CONCLUDED = "concluded"
    STALEMATE = "stalemate"


@dataclass
class Opinion:
    participant_id: str
    topic: str
    stance: str
    confidence: float
    reasoning: Optional[str] = None


@dataclass
class Consensus:
    topic: str
    conclusion: str
    support: float
    participants: List[str]


class CollectiveMind:
    """集体心智 - 分布式审议引擎"""
    
    def __init__(self):
        self._opinions: Dict[str, List[Opinion]] = {}
        self._deliberations: Dict[str, DeliberationStatus] = {}
    
    def submit_opinion(self, opinion: Opinion) -> bool:
        """提交意见"""
        if opinion.topic not in self._opinions:
            self._opinions[opinion.topic] = []
            self._deliberations[opinion.topic] = DeliberationStatus.ACTIVE
        self._opinions[opinion.topic].append(opinion)
        return True
    
    def get_consensus(self, topic: str) -> Optional[Consensus]:
        """获取指定主题的共识"""
        if topic not in self._opinions:
            return None
        
        opinions = self._opinions[topic]
        if not opinions:
            return None
        
        # 简单多数共识
        stances: Dict[str, int] = {}
        for op in opinions:
            stances[op.stance] = stances.get(op.stance, 0) + 1
        
        if not stances:
            return None
        
        conclusion = max(stances, key=stances.get)
        support = stances[conclusion] / len(opinions)
        
        return Consensus(
            topic=topic,
            conclusion=conclusion,
            support=support,
            participants=[op.participant_id for op in opinions]
        )
    
    def conclude_deliberation(self, topic: str) -> bool:
        """结束审议"""
        if topic in self._deliberations:
            self._deliberations[topic] = DeliberationStatus.CONCLUDED
            return True
        return False
