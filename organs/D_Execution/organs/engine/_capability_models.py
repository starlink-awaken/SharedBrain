from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#  Capability Models ≡ Module
# 内涵 ≝ {, Capability, Models}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CapabilityModels)}
# 功能 ⊢ {Capability_Models, Init_Capability, Validate_Models}
# =============================================================================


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
