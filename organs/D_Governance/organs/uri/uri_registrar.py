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
# Uri Registrar ≡ Module
# 内涵 ≝ {Uri, Registrar}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UriRegistrar)}
# 功能 ⊢ {Uri_Registrar, Init_Uri, Validate_Registrar}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: D-Governance owned BOS-URI registration seam.
---

Backward-compatible thin wrapper.
All logic moved to organs.D_Governance.organs.governance.routes.registry.
"""

import importlib  # noqa: F401 - compatibility patch target in unit tests
import inspect
import logging
from functools import wraps

_log = logging.getLogger(__name__)


def _action_from_uri(resource: str, uri: str) -> str | None:
    if not uri.startswith("bos://"):
        return None
    try:
        remainder = uri.split("://", 1)[1]
        path = remainder.split("/", 1)[1]
    except IndexError:
        return None

    resource_parts = [part for part in resource.split("/") if part]
    path_parts = [part for part in path.split("/") if part]
    if not resource_parts or not path_parts:
        return None
    if path_parts[: len(resource_parts)] == resource_parts and len(path_parts) > len(resource_parts):
        return path_parts[len(resource_parts)]
    if len(resource_parts) > 1:
        return resource_parts[-1]
    return None


def _normalize_params(resource: str, uri: str, params: dict[str, object] | None) -> dict[str, object]:
    payload = dict(params or {})
    if payload.get("action") is None:
        action = _action_from_uri(resource, uri)
        if action is not None:
            payload["action"] = action
    return payload


def _wrap_handler(resource: str, handler: object) -> object:
    if inspect.iscoroutinefunction(handler):
        @wraps(handler)
        async def _async(uri: str, params: dict[str, object] | None = None) -> object:
            return await handler(uri, _normalize_params(resource, uri, params))

        return _async

    @wraps(handler)
    def _sync(uri: str, params: dict[str, object] | None = None) -> object:
        return handler(uri, _normalize_params(resource, uri, params))

    return _sync


class _CompatRouter:
    def __init__(self, router: object) -> None:
        self._router = router

    def register(self, domain: str, resource: str, handler: object) -> None:
        self._router.register(domain, resource, _wrap_handler(resource, handler))


def register_governance_routes(router: object) -> None:
    """Register all governance endpoints locally.

    Delegates to GovernanceRouterRegistry for SOLID-compliant routing.
    Kept for backward compatibility.
    """
    from organs.D_Governance.organs.governance.routes.registry import (
        register_governance_routes as _register,
    )

    _register(_CompatRouter(router))
    _log.info("[*] D-Governance domain resources registered")
