"""---
Type: WeightedVoting
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [voting, weighted, governance, stake]
---"""
"""加权投票模块 - 基于权重的投票系统"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class WeightedBallot:
    voter_id: str
    choice: str
    weight: float


class WeightedVoting:
    """加权投票系统"""
    
    def __init__(self):
        self._weights: Dict[str, float] = {}
        self._ballots: Dict[str, List[WeightedBallot]] = {}
    
    def set_voter_weight(self, voter_id: str, weight: float) -> None:
        """设置投票者权重"""
        self._weights[voter_id] = weight
    
    def cast_weighted_vote(
        self,
        vote_id: str,
        voter_id: str,
        choice: str
    ) -> bool:
        """投递加权选票"""
        weight = self._weights.get(voter_id, 1.0)
        if vote_id not in self._ballots:
            self._ballots[vote_id] = []
        self._ballots[vote_id].append(WeightedBallot(
            voter_id=voter_id,
            choice=choice,
            weight=weight
        ))
        return True
    
    def tally_weighted_results(self, vote_id: str) -> Dict[str, float]:
        """统计加权票数"""
        if vote_id not in self._ballots:
            return {}
        results: Dict[str, float] = {}
        for ballot in self._ballots[vote_id]:
            results[ballot.choice] = results.get(ballot.choice, 0.0) + ballot.weight
        return results
    
    def get_total_weight(self, vote_id: str) -> float:
        """获取总权重"""
        if vote_id not in self._ballots:
            return 0.0
        return sum(b.weight for b in self._ballots[vote_id])
