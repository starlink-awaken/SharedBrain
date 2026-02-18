"""
Hive Protocol Standard
Location: 08-infrastructure/02-systems/hive/protocol.py
Description: Standardizes signals for inter-agent communication.
"""

from dataclasses import dataclass, asdict
import json
from typing import Dict, Any

@dataclass
class HiveSignal:
    source: str
    topic: str
    action: str  # "REMEDIATE", "EVOLVE", "AUDIT", "NOTIFY"
    status: str  # "START", "SUCCESS", "FAILURE"
    data: Dict[str, Any]

    def to_json(self):
        return json.dumps(asdict(self))

    @classmethod
    def from_bus_record(cls, record: Dict[str, Any]):
        p = record['payload']
        return cls(
            source=record['source'],
            topic=record['topic'],
            action=p.get('action', 'NOTIFY'),
            status=p.get('status', 'UNKNOWN'),
            data=p.get('data', {})
        )
