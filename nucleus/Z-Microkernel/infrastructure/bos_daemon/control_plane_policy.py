from __future__ import annotations

"""
# ---
# Type: Module
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
# Layer: L3
# ---
"""

from typing import Any, cast

from nucleus.Z_Spore.interfaces.contracts import RolePolicyRecord

_EXECUTION_SCOPE_ALIAS = "bos://execution/*"
_HIGH_BLAST_RADII: frozenset[str] = frozenset({"cluster", "global", "system"})


def is_high_blast_operation(*, governance_scope: str, blast_radius: str) -> bool:
    normalized_scope = governance_scope.strip().lower()
    normalized_radius = blast_radius.strip().lower()
    return normalized_scope == "cluster" or normalized_radius in _HIGH_BLAST_RADII


def normalize_required_fields(
    required_fields: Any,
    *,
    high_blast: bool,
    require_consent_ack: bool,
) -> list[str]:
    if isinstance(required_fields, list):
        normalized = [field for field in required_fields if isinstance(field, str) and field]
    else:
        normalized = []
    if high_blast and "approval_receipt" not in normalized:
        normalized.append("approval_receipt")
    if require_consent_ack and "consent_acknowledged" not in normalized:
        normalized.append("consent_acknowledged")
    return normalized


def normalize_control_plane_policies(
    policies: list[RolePolicyRecord],
    *,
    uri: str,
) -> list[RolePolicyRecord]:
    """Expand the execution-domain alias into the concrete runtime URI."""
    normalized: list[RolePolicyRecord] = []
    for policy in policies:
        if policy.get("resource") == _EXECUTION_SCOPE_ALIAS and uri.startswith("bos://execution/"):
            normalized.append(cast(RolePolicyRecord, {**policy, "resource": uri}))
        else:
            normalized.append(policy)
    return normalized


__all__ = [
    "is_high_blast_operation",
    "normalize_control_plane_policies",
    "normalize_required_fields",
]
