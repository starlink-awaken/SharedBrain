from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Possession binding contracts for cockpit-aware possession runtime projections."
Authority: docs/20-architecture/protocols/sovereignty-possession-contract.md
Tags:
  - possession
  - cockpit
  - binding
  - runtime
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Possession Binding ≡ Module
# 内涵 ≝ {Possession, Binding}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PossessionBinding)}
# 功能 ⊢ {Possession_Binding, Init_Possession, Validate_Binding}
# =============================================================================



from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PossessionBinding:
    """Normalized control-plane binding projected from an active possession."""

    session_id: str
    role_id: str
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    governance_scope: str = ""
    sovereignty_level: str = ""
    cockpit_mode: bool = False
    control_plane: str = "passive"
    controller_session_id: str = ""
    controller_node_id: str = ""
    controlled_worker_ids: list[str] = field(default_factory=list)
    run_mode: str = "possession"
    state: str = "POSSESSED"
    binding_mode: str = "exclusive-single-session"
    session_kind: str = "worker-bound"

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)


@dataclass
class CockpitSession(PossessionBinding):
    """Specialized binding for a cockpit possession session."""

    cockpit_mode: bool = True
    control_plane: str = "cockpit"
    session_kind: str = "cockpit"
