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
All logic moved to organs.governance.routes module.
"""
from __future__ import annotations

import logging

_log = logging.getLogger(__name__)


def register_governance_routes(router: Any) -> None:
    """Register all governance endpoints locally.

    Delegates to GovernanceRouterRegistry for SOLID-compliant routing.
    Kept for backward compatibility.
    """
    from organs.governance.routes import register_governance_routes as _register
    _register(router)
    _log.info("[*] D-Governance domain resources registered")
