from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Mapping, MutableMapping, Set


Role = str
Resource = str
Action = str


ROLES: Set[Role] = {"admin", "developer", "reviewer", "executor"}
RESOURCES: Set[Resource] = {"file", "memory", "workspace", "audit"}
ACTIONS: Set[Action] = {"read", "write", "execute", "delete"}


def _norm(s: str) -> str:
    return (s or "").strip().lower()


def default_policy() -> Dict[Role, Dict[Resource, Set[Action]]]:
    admin: Dict[Resource, Set[Action]] = {r: set(ACTIONS) for r in RESOURCES}
    developer: Dict[Resource, Set[Action]] = {
        "file": {"read", "write", "execute"},
        "memory": {"read", "write"},
        "workspace": {"read", "write", "execute"},
        "audit": {"read", "execute"},
    }

    reviewer: Dict[Resource, Set[Action]] = {
        "file": {"read"},
        "memory": {"read"},
        "workspace": {"read"},
        "audit": {"read", "execute"},
    }

    executor: Dict[Resource, Set[Action]] = {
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
    policy: MutableMapping[Role, MutableMapping[Resource, Set[Action]]],
) -> Dict[Role, Dict[Resource, Set[Action]]]:
    normalized: Dict[Role, Dict[Resource, Set[Action]]] = {}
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
