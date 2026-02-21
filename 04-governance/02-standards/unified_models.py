from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from enum import Enum


class EventType(Enum):
    AUTHORIZATION = "auth"
    SECURITY = "security"
    GOVERNANCE = "gov"
    SYSTEM = "system"
    COGNITION = "cog"
    MEMORY = "mem"


@dataclass
class ActionIntent:
    """Unified Data Model for system actions."""

    actor: str
    operation: str
    target_path: str
    target_layer: int
    actor_layer: int
    reversible: bool = True
    priority: int = 5
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthResult:
    """Unified result model for authorization checks."""

    decision: str  # "permit", "deny"
    reason: str
    rule_id: str
    risk_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
