from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

from typing import Final

_BOS_URI_PREFIX: Final[str] = "bos://"
_EXECUTION_URI_PREFIX: Final[str] = "bos://execution/"
CONTROL_PLANE_MODE_SESSION_GATE: Final[str] = "session_auto_attach_and_gate"
CONTROL_PLANE_MODE_PASSTHROUGH: Final[str] = "passthrough_only"
_EXECUTION_FALLBACK_ALLOWLIST: Final[frozenset[str]] = frozenset(
    {
        "bos://execution/swarm/governance_action",
    }
)


def describe_bos_uri_contract(uri: str) -> dict[str, str | bool]:
    """Return the frozen Wave 1 BOS-URI execution/control-plane contract."""
    normalized = str(uri).strip()
    if normalized.startswith(_EXECUTION_URI_PREFIX):
        control_plane_mode = CONTROL_PLANE_MODE_SESSION_GATE
    elif normalized.startswith(_BOS_URI_PREFIX):
        control_plane_mode = CONTROL_PLANE_MODE_PASSTHROUGH
    else:
        control_plane_mode = CONTROL_PLANE_MODE_PASSTHROUGH

    return {
        "uri": normalized,
        "daemon_required": normalized.startswith(_BOS_URI_PREFIX),
        "control_plane_mode": control_plane_mode,
        "fallback_allowed": normalized in _EXECUTION_FALLBACK_ALLOWLIST,
    }


def expects_control_plane_gate(uri: str) -> bool:
    """Return True when the daemon should consume and evaluate ``_control_plane``."""
    contract = describe_bos_uri_contract(uri)
    return contract["control_plane_mode"] == CONTROL_PLANE_MODE_SESSION_GATE


def is_execution_fallback_allowed(uri: str) -> bool:
    """Return True when unresolved execution RPCs may use the fallback facade."""
    contract = describe_bos_uri_contract(uri)
    return contract["fallback_allowed"] is True


def is_execution_fallback_candidate(result: object, uri: str) -> bool:
    """Return True when an allowlisted URI produced an unresolved-route router error."""
    normalized_uri = str(uri).strip()
    if not is_execution_fallback_allowed(normalized_uri):
        return False
    if not isinstance(result, dict) or result.get("status") != "error":
        return False
    if str(result.get("code", "")).strip() != "uri_unresolved":
        return False
    detail = result.get("detail")
    if not isinstance(detail, dict):
        return False
    if str(detail.get("reason", "")).strip() != "route_unresolved":
        return False
    unresolved_uri = str(detail.get("uri", "")).strip()
    return not unresolved_uri or unresolved_uri == normalized_uri
