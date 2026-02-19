from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

@dataclass
class Node:
    id: str
    layer: str
    type: str
    ideal_state: float = 1.0
    actual_state: float = 0.0
    performance_score: Optional[float] = None # Added for Skill-Insight

@dataclass
class RuleNode(Node):
    constraint: Dict[str, Any] = field(default_factory=dict)
    severity: str = "REQUIRED"

@dataclass
class ConceptNode(Node):
    definition: str = ""
    relations: List[str] = field(default_factory=list)

@dataclass
class Edge:
    source: str
    target: str
    type: str
    weight: float

@dataclass
class ComplianceEdge(Edge):
    violation_details: Optional[str] = None
