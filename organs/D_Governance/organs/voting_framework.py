"""---
Type: VotingFramework
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [voting, governance, decision, democracy]
---"""
"""投票框架模块 - 管理治理投票流程"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class VoteStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class VoteType(str, Enum):
    SIMPLE = "simple"
    WEIGHTED = "weighted"
    QUADRATIC = "quadratic"


@dataclass
class Vote:
    vote_id: str
    topic: str
    options: List[str]
    status: VoteStatus
    voters: List[str]
    deadline: Optional[datetime] = None


@dataclass
class Ballot:
    ballot_id: str
    vote_id: str
    voter_id: str
    choice: str
    timestamp: datetime


class VotingFramework:
    """投票框架"""
    
    def __init__(self):
        self._votes: Dict[str, Vote] = {}
        self._ballots: Dict[str, List[Ballot]] = {}
    
    def create_vote(self, vote: Vote) -> bool:
        """创建投票"""
        self._votes[vote.vote_id] = vote
        self._ballots[vote.vote_id] = []
        return True
    
    def cast_vote(self, ballot: Ballot) -> bool:
        """投递选票"""
        if ballot.vote_id not in self._votes:
            return False
        vote = self._votes[ballot.vote_id]
        if vote.status != VoteStatus.OPEN:
            return False
        if ballot.voter_id not in vote.voters:
            return False
        if ballot.choice not in vote.options:
            return False
        self._ballots[ballot.vote_id].append(ballot)
        return True
    
    def close_vote(self, vote_id: str) -> bool:
        """结束投票"""
        if vote_id in self._votes:
            self._votes[vote_id].status = VoteStatus.CLOSED
            return True
        return False
    
    def tally_results(self, vote_id: str) -> Dict[str, int]:
        """统计票数"""
        if vote_id not in self._ballots:
            return {}
        results: Dict[str, int] = {}
        for ballot in self._ballots[vote_id]:
            results[ballot.choice] = results.get(ballot.choice, 0) + 1
        return results
