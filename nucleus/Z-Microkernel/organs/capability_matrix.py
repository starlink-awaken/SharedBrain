from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Capability Matrix ≡ Module
# 内涵 ≝ {Capability, Matrix}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CapabilityMatrix)}
# 功能 ⊢ {Capability_Matrix, Init_Capability, Validate_Matrix}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "CapabilityMatrix requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


logger = logging.getLogger(__name__)


@dataclass
class Capability:
    cap_id: str
    name: str
    version: str
    provider: str
    requires: list[str] = field(default_factory=list)


class CapabilityMatrix(BaseMembrane):
    """Tracks capabilities, their providers, and dependency requirements."""

    def __init__(self, metadata_path: str = "capability_matrix") -> None:
        super().__init__(metadata_path=metadata_path)
        self._capabilities: dict[str, Capability] = {}

    def register_capability(self, cap: Capability) -> None:
        self._capabilities[cap.cap_id] = cap
        logger.info(
            "Registered capability %s (provider=%s)", cap.cap_id, cap.provider
        )

    def has_capability(self, cap_id: str) -> bool:
        return cap_id in self._capabilities

    def get_capabilities(self, provider: str) -> list[Capability]:
        return [c for c in self._capabilities.values() if c.provider == provider]

    def check_requirements(self, cap_id: str) -> tuple[bool, list[str]]:
        if cap_id not in self._capabilities:
            return False, [cap_id]
        cap = self._capabilities[cap_id]
        missing = [r for r in cap.requires if r not in self._capabilities]
        return len(missing) == 0, missing

    def get_providers_for(self, cap_id: str) -> list[str]:
        return [
            c.provider for c in self._capabilities.values() if c.cap_id == cap_id
        ]

    def find_gaps(self) -> list[str]:
        all_required: set[str] = set()
        for cap in self._capabilities.values():
            all_required.update(cap.requires)
        return sorted(all_required - set(self._capabilities.keys()))

    def get_dependency_chain(self, cap_id: str) -> list[str]:
        visited: list[str] = []
        seen: set[str] = set()

        def _walk(cid: str) -> None:
            if cid in seen or cid not in self._capabilities:
                return
            seen.add(cid)
            for req in self._capabilities[cid].requires:
                _walk(req)
            visited.append(cid)

        _walk(cap_id)
        return visited

    def export_matrix(self) -> dict:
        return {
            cap_id: {
                "name": cap.name,
                "version": cap.version,
                "provider": cap.provider,
                "requires": list(cap.requires),
            }
            for cap_id, cap in self._capabilities.items()
        }
