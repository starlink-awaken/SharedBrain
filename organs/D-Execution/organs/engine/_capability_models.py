from __future__ import annotations

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""Leaf dataclass definitions for capability_registry — no intra-package imports.

Kept in a separate module so that @dataclass decorators fire before the
capability_registry module is fully initialised, avoiding the Python 3.14
sys.modules[__module__] == None AttributeError that occurs in circular-import
scenarios.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentCard:
    agent_id: str
    agent_instance_id: str
    persona: str
    capabilities: list[str]
    max_concurrency: int = 1
    priority_affinity: list[int] = field(default_factory=lambda: [0, 1, 2, 3])
    endpoint: str = "local"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskRequest:
    task_id: str
    required_capabilities: list[str]
    preferred_capabilities: list[str] = field(default_factory=list)
    priority: int = 2
    payload: dict[str, Any] = field(default_factory=dict)
    timeout: float = 3600.0
