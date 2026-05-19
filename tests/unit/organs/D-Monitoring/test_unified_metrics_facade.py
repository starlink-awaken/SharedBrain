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
# Test Unified Metrics Facade ≡ Test
# 内涵 ≝ {Test, Unified, Metrics, Facade}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestUnifiedMetricsFacade)}
# 功能 ⊢ {Test_Unified, Unified_Metrics, Metrics_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: unit
# status: active
# ---

import organs.D_Harvest.observability as harvest_observability
from organs.D_Monitoring.organs.unified_metrics_facade import UnifiedMetricsFacade


class _SentinelHarvestCollector:
    def export_prometheus(self) -> str:
        return "harvest_metric 1"


def test_unified_metrics_facade_uses_public_harvest_observability_api(monkeypatch):
    sentinel = _SentinelHarvestCollector()
    monkeypatch.setattr(harvest_observability, "get_global_collector", lambda: sentinel)

    facade = UnifiedMetricsFacade()
    facade._ensure_init()

    assert facade._harvest_collector is sentinel
