from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 0.1.0
Owner: '@Prime'
Layer: L1 (Z-Microkernel)
Domain: Health-Observability
Summary: 'IThreatDataProvider Protocol — decouples health_controller from D-Immunity implementation'
Tags: [interface, protocol, threat, health, decoupling]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Threat Protocol ≡ Module
# 内涵 ≝ {Health, Threat, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HealthThreatProtocol)}
# 功能 ⊢ {Health_Threat, Threat_Protocol, Protocol_Init}
# =============================================================================



from abc import ABC, abstractmethod
from typing import Any


class IThreatDataProvider(ABC):
    """Abstract protocol for threat data retrieval.

    Implementations live in D-Immunity (e.g. ThreatResponseHandler).
    Z-Microkernel health_controller must never import implementations directly;
    it resolves providers via ``bos://`` URI routing or boot-time registration.
    """

    @abstractmethod
    def top_threat_sources(self, n: int = 5) -> list[dict[str, Any]]:
        """Return top-N threat sources ranked by severity.

        Args:
            n: Number of sources to return.

        Returns:
            List of threat-source score dictionaries.
        """
        ...
