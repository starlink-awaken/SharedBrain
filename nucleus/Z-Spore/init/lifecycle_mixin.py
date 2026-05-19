from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Summary: "LifecycleMixin — extracted from BaseMembrane god class (decomposition step 1)"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lifecycle Mixin ≡ Module
# 内涵 ≝ {Lifecycle, Mixin}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LifecycleMixin)}
# 功能 ⊢ {Lifecycle_Mixin, Init_Lifecycle, Validate_Mixin}
# =============================================================================

# 🧱 B-OS Lifecycle Mixin
# 目的: 提供器官的生命周期管理 (initialize / shutdown) 及安全网关发现。
# 从 BaseMembrane 提取以分离关注点。


import logging
from typing import Any

_log = logging.getLogger(__name__)


class LifecycleMixin:
    """Lifecycle management mixin for B-OS organs.

    Provides IOrgan.initialize() / shutdown() implementation and
    the three-phase security gateway discovery protocol (M2-T4).

    Expects the consuming class to set the following instance attributes
    in __init__ before calling initialize():
        - self.status         (str)
        - self._security_gateway  (Any | None)
        - self.metadata_path  (str)
    """

    def initialize(self) -> None:
        """IOrgan.initialize implementation.

        Sets status to ACTIVE and attempts security gateway discovery.
        """
        self.status = "ACTIVE"
        # 尝试连接安全网关 (动态发现, M2-T4)
        try:
            self._security_gateway = self._discover_security_gateway()
        except Exception as exc:  # noqa: BLE001 — dynamic security gateway discovery (3-phase); discovery chain may raise unpredictably
            _log.info("⚠️ [BaseMembrane] Failed to connect security gateway: %s", exc)

    def _discover_security_gateway(self) -> Any | None:
        """三阶段安全网关发现 (Three-phase security gateway discovery):

        1. 环境变量 BOS_SECURITY_GATEWAY (覆盖所有自动发现)
        2. SynapseRegistry.discover(capabilities=["security.gateway"])
        3. None (降级运行，跳过网关校验)

        Returns:
            Gateway identifier string, or None when unavailable.
        """
        import os

        # Phase 1: environment variable override
        gw_env = os.environ.get("BOS_SECURITY_GATEWAY")
        if gw_env:
            _log.debug("[BaseMembrane] Security gateway from env: %s", gw_env)
            return gw_env

        # Phase 2: SynapseRegistry dynamic discovery
        try:
            from nucleus.Z_Microkernel.organs.synapse_registry import get_synapse_registry

            registry = get_synapse_registry()
            if registry is None:
                _log.debug("[BaseMembrane] Registry not available (stub/None)")
            else:
                records = registry.discover(required_capabilities=["security.gateway"])
                if records:
                    gw = records[0].synapse_id
                    _log.debug("[BaseMembrane] Security gateway discovered via registry: %s", gw)
                    return gw
        except Exception as exc:  # noqa: BLE001 — registry discovery is non-fatal
            _log.debug("[BaseMembrane] Registry discovery failed (non-fatal): %s", exc)

        # Phase 3: degrade gracefully
        _log.debug("[BaseMembrane] No security gateway found, running without")
        return None

    def shutdown(self) -> None:
        """IOrgan.shutdown implementation.

        Sets status to SHUTDOWN and releases any held resources.
        """
        self.status = "SHUTDOWN"
