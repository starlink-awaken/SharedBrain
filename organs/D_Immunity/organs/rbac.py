from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
from collections.abc import Iterable, Mapping, MutableMapping
from dataclasses import dataclass

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 🛡️ RBAC 权限控制 (Role-Based Access Control)
# 目的: 实现基于角色的访问控制系统，定义角色、资源、动作和权限策略

_log = logging.getLogger(__name__)
Role = str
Resource = str
Action = str


ROLES: set[Role] = {"admin", "developer", "reviewer", "executor"}
RESOURCES: set[Resource] = {"file", "memory", "workspace", "audit"}
ACTIONS: set[Action] = {"read", "write", "execute", "delete"}


def _norm(s: str) -> str:
    return (s or "").strip().lower()


def default_policy() -> dict[Role, dict[Resource, set[Action]]]:
    admin: dict[Resource, set[Action]] = {r: set(ACTIONS) for r in RESOURCES}
    developer: dict[Resource, set[Action]] = {
        "file": {"read", "write", "execute"},
        "memory": {"read", "write"},
        "workspace": {"read", "write", "execute"},
        "audit": {"read", "execute"},
    }

    reviewer: dict[Resource, set[Action]] = {
        "file": {"read"},
        "memory": {"read"},
        "workspace": {"read"},
        "audit": {"read", "execute"},
    }

    executor: dict[Resource, set[Action]] = {
        "file": {"read"},
        "memory": {"write", "read"},
        "workspace": {"execute", "read", "write"},
        "audit": {"read"},
    }

    return {
        "admin": admin,
        "developer": developer,
        "reviewer": reviewer,
        "executor": executor,
    }


@dataclass(frozen=True)
class Decision:
    allowed: bool
    role: str
    resource: str
    action: str
    reason: str = ""


def is_allowed(
    role: Role,
    resource: Resource,
    action: Action,
    policy: Mapping[Role, Mapping[Resource, Iterable[Action]]] | None = None,
) -> Decision:
    r = _norm(role)
    res = _norm(resource)
    act = _norm(action)

    if r not in ROLES:
        return Decision(False, r, res, act, reason="unknown_role")
    if res not in RESOURCES:
        return Decision(False, r, res, act, reason="unknown_resource")
    if act not in ACTIONS:
        return Decision(False, r, res, act, reason="unknown_action")

    p = policy or default_policy()
    allowed_actions = set(p.get(r, {}).get(res, []))
    if act in allowed_actions:
        return Decision(True, r, res, act)
    return Decision(False, r, res, act, reason="denied_by_policy")


def ensure_policy_shape(
    policy: MutableMapping[Role, MutableMapping[Resource, set[Action]]],
) -> dict[Role, dict[Resource, set[Action]]]:
    normalized: dict[Role, dict[Resource, set[Action]]] = {}
    for role, resources in (policy or {}).items():
        rr = _norm(role)
        if not rr:
            continue
        normalized.setdefault(rr, {})
        for resource, actions in (resources or {}).items():
            res = _norm(resource)
            if not res:
                continue
            normalized[rr][res] = {_norm(a) for a in (actions or set()) if _norm(a)}
    return normalized
