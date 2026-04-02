"""---
Type: DecisionJournal
Layer: L2
Domain: D-Governance
Status: ACTIVE
Updated: "2026-04-02"
Authority: 2
Compiled-From: []
Keywords: [decision, journal, audit, governance]
---"""
"""决策日志模块 - 记录和审计治理决策"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DecisionEntry:
    entry_id: str
    decision_id: str
    timestamp: datetime
    decision_maker: str
    decision_type: str
    context: Dict[str, Any]
    outcome: Optional[str] = None


class DecisionJournal:
    """决策日志记录器"""
    
    def __init__(self):
        self._entries: Dict[str, DecisionEntry] = {}
        self._decisions: Dict[str, List[DecisionEntry]] = {}
    
    def log_decision(self, entry: DecisionEntry) -> bool:
        """记录决策"""
        self._entries[entry.entry_id] = entry
        if entry.decision_id not in self._decisions:
            self._decisions[entry.decision_id] = []
        self._decisions[entry.decision_id].append(entry)
        return True
    
    def get_decision_history(self, decision_id: str) -> List[DecisionEntry]:
        """获取决策历史"""
        return self._decisions.get(decision_id, [])
    
    def query_entries(
        self,
        decision_type: Optional[str] = None,
        maker: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[DecisionEntry]:
        """查询决策日志"""
        results = list(self._entries.values())
        if decision_type:
            results = [e for e in results if e.decision_type == decision_type]
        if maker:
            results = [e for e in results if e.decision_maker == maker]
        if since:
            results = [e for e in results if e.timestamp >= since]
        return results
