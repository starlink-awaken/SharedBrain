"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "SharedBrain B-OS Universal Synapse Architecture Interfaces"
---
"""

import hashlib
import json
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentCard:
    """Agent capability card"""

    capabilities: list[str]
    cost_class: str  # e.g., 'low', 'medium', 'high'
    mode: str  # e.g., 'active', 'passive'
    max_eu_budget: float = 100.0


@dataclass
class Receipt:
    """Receipt for accepting a task"""

    envelope_id: str
    status: str = "ACCEPTED"
    timestamp: float = field(default_factory=time.time)
    reason: str = ""  # Rejection reason if status != ACCEPTED
    estimated_eu: float = 0.0  # Estimated EU consumption


@dataclass
class MessageEnvelope:
    """Universal Message Envelope for Synapse Communication"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source: str = ""
    target: str = ""
    type: str = "COMMAND"  # COMMAND, EVENT, RECEIPT, RESULT, ERROR
    payload: dict[str, Any] = field(default_factory=dict)
    context_hash: str = ""
    eu_budget: float = 0.0
    ttl: int = 0

    def __post_init__(self) -> None:
        if self.eu_budget < 0:
            raise ValueError(f"eu_budget must be >= 0, got {self.eu_budget}")
        if not self.context_hash:
            self.context_hash = hashlib.sha256(
                json.dumps(self.payload, sort_keys=True, default=str).encode()
            ).hexdigest()[:16]


class ISynapseWorker(ABC):
    """Base interface for all Synapse Workers"""

    @abstractmethod
    def describe(self) -> AgentCard:
        """Return capability card: capabilities, cost_class, mode"""
        pass

    @abstractmethod
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """Accept a task and return a receipt. Raise exception if rejected."""
        pass

    @abstractmethod
    def heartbeat(self) -> dict[str, Any]:
        """Return current status: load, health, remaining EU"""
        pass
