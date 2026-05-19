from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Summary: "RegistryClientMixin — extracted from BaseMembrane god class (decomposition step 3)"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Registry Mixin ≡ Module
# 内涵 ≝ {Registry, Mixin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RegistryMixin)}
# 功能 ⊢ {Registry_Mixin, Init_Registry, Validate_Mixin}
# =============================================================================

# 🧱 B-OS Registry Client Mixin
# 目的: 提供器官向 D-Execution Coordinator 注册的能力。
# 从 BaseMembrane 提取以分离关注点。


import logging
from typing import Any

_log = logging.getLogger(__name__)


class RegistryClientMixin:
    """Coordinator registration client for B-OS organs.

    Provides ``_register_with_coordinator()`` which follows the single
    boundary-crossing pattern (ARCH-02): all cross-domain imports are
    performed lazily inside the method, never at module level.

    Expects the consuming class to expose:
        - self.organ_id     (str)
        - self.organ_name   (str)
        - self.metadata_path (str)
        - self.status        (str)
    """

    def _register_with_coordinator(self, coordinator: Any | None = None) -> bool:
        """Register this organ with the D-Execution Coordinator.

        Follows a best-effort, non-blocking pattern: failures are logged at
        DEBUG level and never propagate to the caller so that organ startup
        is never blocked by coordinator unavailability.

        Args:
            coordinator: An already-resolved Coordinator instance, or None
                         to auto-discover via ``_load_coordinator_class()``.

        Returns:
            True  — registration succeeded.
            False — coordinator unavailable or registration failed.
        """
        try:
            if coordinator is None:
                # Lazy boundary crossing — ARCH-02 compliant
                from nucleus.Z_Spore.init.base_membrane import (  # noqa: PLC0415
                    _load_coordinator_class,
                )

                CoordinatorClass = _load_coordinator_class()
                if CoordinatorClass is None:
                    _log.debug("[RegistryMixin] Coordinator unavailable — skipping registration")
                    return False
                coordinator = CoordinatorClass

            organ_info: dict[str, Any] = {
                "organ_id": getattr(self, "organ_id", "unknown"),
                "organ_name": getattr(self, "organ_name", "unknown"),
                "metadata_path": getattr(self, "metadata_path", "unknown"),
                "status": getattr(self, "status", "UNKNOWN"),
            }

            _log.debug(
                "[RegistryMixin] Registering organ with coordinator: %s",
                organ_info["organ_name"],
            )

            # Delegate to coordinator.register_organ if the method exists;
            # fall back gracefully when the coordinator is a lightweight stub.
            if hasattr(coordinator, "register_organ"):
                coordinator.register_organ(organ_info)

            return True

        except Exception as exc:  # noqa: BLE001 — registration is best-effort; must not interrupt organ startup
            _log.debug("[RegistryMixin] Registration failed (non-fatal): %s", exc)
            return False
