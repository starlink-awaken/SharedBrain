"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "HiveNode - canonical sovereign hive node schema projected from templates, runtime carriers, and lineage."
Authority: docs/20-architecture/protocols/hive-node-contract.md
Tags:
  - hive-node
  - sovereignty
  - assembly
  - runtime
---
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class HiveNode:
    """Canonical sovereign hive node schema for the compatibility track."""

    node_id: str
    role_id: str
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    run_mode: str = "native"
    risk_tier: str = "standard"
    governance_scope: str = ""
    sovereignty_level: str = ""
    identity_profile: dict[str, Any] = field(default_factory=dict)
    persona_profile: dict[str, Any] = field(default_factory=dict)
    skill_bundle: list[str] = field(default_factory=list)
    tool_bundle: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    governance: dict[str, Any] = field(default_factory=dict)
    lineage: dict[str, Any] = field(default_factory=dict)
    runtime_state: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)
