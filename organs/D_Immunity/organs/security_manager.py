from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

# mypy: disable-error-code=no-redef


import logging
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .rbac import Decision, is_allowed

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as _BaseMembrane
except ImportError:

    class _BaseMembrane:
        def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None:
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
# 🔐 安全管理器 (Security Manager)
# 目的: 实现安全管理功能，包括权限检查、敏感信息检测和安全策略执行

_log = logging.getLogger(__name__)
_SENSITIVE_KEY_RE = re.compile(r"^(?:password|passphrase|api[_-]?key|secret|token)$", re.IGNORECASE)
_SENSITIVE_INLINE_RE = re.compile(
    r"\b(password|passphrase|api[_-]?key|secret|token)\b\s*([:=])\s*([^\s,;]+)",
    re.IGNORECASE,
)


def _norm(s: str) -> str:
    return (s or "").strip().lower()


@dataclass(frozen=True)
class PermissionContext:
    agent_id: str
    resource: str
    action: str
    role: str


class SecurityManager(_BaseMembrane):
    def __init__(
        self,
        archetype_loader: object | None = None,
        role_overrides: Mapping[str, str] | None = None,
        default_role: str | None = None,
        policy: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/security_manager.py")
        self._loader = archetype_loader
        self._role_overrides = dict(role_overrides or {})
        self._default_role = _norm(default_role or os.environ.get("BOS_DEFAULT_ROLE", "developer"))
        self._policy = policy
        self.last_decision: Decision | None = None

    def _get_agent_role(self, agent_id: str) -> str:
        if agent_id in self._role_overrides:
            return _norm(self._role_overrides[agent_id])

        direct = os.environ.get("BOS_AGENT_ROLE") or os.environ.get("BOS_ROLE")
        if direct:
            return _norm(direct)

        per_agent_key = f"BOS_ROLE_{agent_id.upper().replace('-', '_')}"
        per_agent = os.environ.get(per_agent_key)
        if per_agent:
            return _norm(per_agent)

        if self._loader is not None and hasattr(self._loader, "get_agent"):
            try:
                data = self._loader.get_agent(agent_id)
            except (AttributeError, KeyError, TypeError):
                data = None
            if isinstance(data, dict):
                for k in ("rbac_role",):
                    if k in data and isinstance(data[k], str):
                        return _norm(data[k])
                raw_meta = data.get("metadata")
                meta: dict[str, Any] = raw_meta if isinstance(raw_meta, dict) else {}
                for k in ("rbac_role", "role"):
                    v = meta.get(k)
                    if isinstance(v, str) and _norm(v) in (
                        "admin",
                        "developer",
                        "reviewer",
                        "executor",
                    ):
                        return _norm(v)

        return self._default_role

    def check_permission(
        self,
        agent_id: str,
        resource: str,
        action: str,
        *,
        raise_on_deny: bool = True,
    ) -> bool:
        role = self._get_agent_role(agent_id)
        decision = is_allowed(role, resource, action, policy=self._policy)
        self.last_decision = decision
        if decision.allowed:
            return True
        if raise_on_deny:
            raise PermissionError(
                f"permission_denied: role={decision.role} resource={decision.resource} action={decision.action} reason={decision.reason}"
            )
        return False

    def filter_sensitive_info(self, content: object) -> object:
        if content is None:
            return None

        if isinstance(content, str):
            return _SENSITIVE_INLINE_RE.sub(
                lambda m: f"{m.group(1)}{m.group(2)}[REDACTED]", content
            )

        if isinstance(content, bytes):
            return content

        if isinstance(content, list):
            return [self.filter_sensitive_info(v) for v in content]

        if isinstance(content, tuple):
            return tuple(self.filter_sensitive_info(v) for v in content)

        if isinstance(content, dict):
            out: dict[object, object] = {}
            for k, v in content.items():
                if isinstance(k, str) and _SENSITIVE_KEY_RE.match(k.strip()):
                    out[k] = "[REDACTED]"
                else:
                    out[k] = self.filter_sensitive_info(v)
            return out

        return content
